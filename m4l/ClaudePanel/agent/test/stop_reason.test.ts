import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent } from "../src/agent";
import { CFG, FakeClient, FakeMcp, FakeUi, msg, text, thinking, toolUse, TOOLS } from "./helpers";

function setup(steps: ConstructorParameters<typeof FakeClient>[0]) {
  const client = new FakeClient(steps);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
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

test("max_tokens: one request, error, dangling tool_use closed", async () => {
  const { client, ui, agent } = setup([msg([thinking(), toolUse("t1", "set_track", { track: 0 })], "max_tokens")]);
  await agent.run("x");
  assert.equal(client.calls.length, 1);
  assert.equal(ui.ofType("error").length, 1);
  assert.match(ui.ofType("error")[0].message, /잘렸습니다/);
  assert.equal(agent.messages.length, 3);
  assert.equal(agent.messages[2].content[0].tool_use_id, "t1");
  assert.equal(agent.messages[2].content[0].is_error, true);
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

test("pause_turn more than three times stops", async () => {
  const { client, ui, agent } = setup([msg([thinking()], "pause_turn")]);
  await agent.run("x");
  assert.equal(client.calls.length, 4);
  assert.equal(ui.ofType("error").length, 1);
});

test("endless tool_use stops at 30 requests with an error; next run works", async () => {
  let n = 0;
  const { client, ui, agent } = setup([() => msg([toolUse(`t${n++}`, "get_track", { track: 0 })], "tool_use")]);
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
