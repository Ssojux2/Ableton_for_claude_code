import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, COMPACT_NOTICE, CUT_OFF, MAX_OUTPUT_RECOVERY, RESUME_PROMPT } from "../src/agent";
import { CFG, FakeClient, FakeMcp, FakeUi, msg, text, thinking, toolUse, TOOLS } from "./helpers";

function setup(steps: ConstructorParameters<typeof FakeClient>[0], cfg = CFG) {
  const client = new FakeClient(steps);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg, tools: TOOLS });
  return { client, ui, agent };
}

test("refusal: one request, error, partial output not echoed", async () => {
  const { client, ui, agent } = setup([msg([text("partial")], "refusal")]);
  await agent.run("x");
  assert.equal(client.calls.length, 1);
  assert.equal(ui.ofType("error").length, 1);
  assert.equal(agent.messages.length, 1);
  assert.equal(agent.messages[0].role, "user");
});

test("max_tokens: resumes on its own; dangling tool_use closed in the same user message as the resume prompt", async () => {
  const cut = msg([thinking(), toolUse("t1", "set_track", { track: 0 })], "max_tokens");
  const { client, ui, agent } = setup([cut, msg([text("done")], "end_turn")]);
  await agent.run("x");
  assert.equal(client.calls.length, 2);
  assert.equal(ui.ofType("error").length, 0);
  assert.equal(ui.ofType("notice").length, 1);
  assert.deepEqual(agent.messages[2], {
    role: "user",
    content: [
      { type: "tool_result", tool_use_id: "t1", content: CUT_OFF, is_error: true },
      { type: "text", text: RESUME_PROMPT },
    ],
  });
  assert.equal(client.calls[1].params.messages.length, 3);
  assert.equal(agent.messages.at(-1)!.role, "assistant");
});

test("max_tokens more than MAX_OUTPUT_RECOVERY times stops with tool_use answered", async () => {
  const { client, ui, agent } = setup([msg([toolUse("t1", "set_track", { track: 0 })], "max_tokens")]);
  await agent.run("x");
  assert.equal(client.calls.length, MAX_OUTPUT_RECOVERY + 1);
  assert.equal(ui.ofType("notice").length, MAX_OUTPUT_RECOVERY);
  assert.equal(ui.ofType("error").length, 1);
  assert.match(ui.ofType("error")[0].message, /출력 한도/);
  const last = agent.messages.at(-1)!;
  assert.deepEqual(last, { role: "user", content: [{ type: "tool_result", tool_use_id: "t1", content: CUT_OFF, is_error: true }] });
  // the next run is a valid request again
  assert.equal(agent.isBusy, false);
});

test("compaction: block is echoed back, a notice is shown once, compaction tokens are billed", async () => {
  const compaction = { type: "compaction", content: "Summary: tempo set to 100.", encrypted_content: null };
  const usage = {
    input_tokens: 1000,
    output_tokens: 100,
    iterations: [
      { type: "compaction", input_tokens: 160_000, output_tokens: 2000 },
      { type: "message", input_tokens: 1000, output_tokens: 100 },
    ],
  };
  const first = msg([compaction, text("계속합니다")], "end_turn", usage);
  const { client, ui, agent } = setup([first, msg([text("ok")], "end_turn")]);
  await agent.run("x");
  assert.deepEqual(agent.messages[1].content[0], compaction);
  assert.deepEqual(ui.ofType("notice").map((n) => n.text), [COMPACT_NOTICE]);
  assert.deepEqual(agent.history().filter((h) => h.kind === "notice"), [{ kind: "notice", text: COMPACT_NOTICE }]);
  const u = ui.ofType("usage").at(-1)!;
  assert.equal(u.turn.input, 161_000);
  assert.equal(u.turn.output, 2100);
  assert.equal(u.costTurn, (161_000 * 4 + 2100 * 20) / 1e6);
  await agent.run("y");
  assert.deepEqual(client.calls[1].params.messages[1].content[0], compaction);
});

test("pause_turn twice then end_turn: three requests with the same history", async () => {
  const p1 = msg([thinking("a")], "pause_turn");
  const p2 = msg([thinking("b")], "pause_turn");
  const { client, ui, agent } = setup([p1, p2, msg([text("done")], "end_turn")]);
  await agent.run("x");
  assert.equal(client.calls.length, 3);
  assert.equal(ui.ofType("error").length, 0);
  assert.equal(client.calls[1].params.messages.length, 2);
  assert.equal(client.calls[2].params.messages.length, 3);
  assert.deepEqual(client.calls[2].params.messages[1].content, p1.content);
});

test("pause_turn keeps going (no separate cap) until maxIter, if one is set", async () => {
  const { client, ui, agent } = setup([msg([thinking()], "pause_turn")], { ...CFG, maxIter: 6 });
  await agent.run("x");
  assert.equal(client.calls.length, 6);
  assert.equal(ui.ofType("error").length, 1);
});

test("no maxIter: a long tool loop runs to end_turn", async () => {
  let n = 0;
  const { client, ui, agent } = setup([() => (n < 40 ? msg([toolUse(`t${n++}`, "get_track", { track: 0 })], "tool_use") : msg([text("done")], "end_turn"))]);
  await agent.run("loop");
  assert.equal(client.calls.length, 41);
  assert.equal(ui.ofType("error").length, 0);
});

test("endless tool_use stops at maxIter 30 with an error; next run works", async () => {
  let n = 0;
  const { client, ui, agent } = setup([() => msg([toolUse(`t${n++}`, "get_track", { track: 0 })], "tool_use")], { ...CFG, maxIter: 30 });
  await agent.run("loop");
  assert.equal(client.calls.length, 30);
  const errors = ui.ofType("error");
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /30/);
  // history ends with the tool results: every tool_use is answered
  const last = agent.messages.at(-1)!;
  assert.equal(last.role, "user");
  assert.equal(last.content[0].type, "tool_result");
  assert.equal(agent.isBusy, false);
});

test("API error surfaces as an error event and frees the agent", async () => {
  const { ui, agent } = setup([Object.assign(new Error("overloaded"), { status: 529 })]);
  await agent.run("x");
  assert.equal(ui.ofType("error").length, 1);
  assert.match(ui.ofType("error")[0].message, /529/);
  assert.equal(agent.isBusy, false);
});

test("compaction rejected with a 400: retried once without it, later requests stay without it", async () => {
  const err = Object.assign(new Error("context_management.edits.0: compact_20260112 is not available"), { status: 400 });
  const { client, ui, agent } = setup([err, msg([text("ok")], "end_turn")]);
  await agent.run("x");
  assert.equal(ui.ofType("error").length, 0);
  assert.equal(client.calls.length, 2);
  assert.ok(client.calls[0].params.context_management);
  assert.equal("context_management" in client.calls[1].params, false);
  assert.equal(client.calls[1].headers?.["anthropic-beta"], "server-side-fallback-2026-07-01");
  await agent.run("y");
  assert.equal("context_management" in client.calls[2].params, false);
});
