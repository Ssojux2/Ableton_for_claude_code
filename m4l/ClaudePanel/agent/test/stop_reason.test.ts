import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, AUTH_ERROR, COMPACT_NOTICE, CUT_OFF, KEY_IN_MESSAGE, MAX_OUTPUT_RECOVERY, RESUME_PROMPT, RETENTION_ERROR } from "../src/agent";
import { assertHistoryValid, assertPrefixKept, CFG, FAKE_KEY, FakeClient, FakeMcp, FakeUi, HANG, msg, type Step, text, thinking, toolUse, TOOLS } from "./helpers";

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
  assertHistoryValid(client, agent);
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
  await agent.run("계속");
  assertHistoryValid(client, agent);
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
  assertHistoryValid(client, agent);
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

const apiError = (status: number, message: string) => Object.assign(new Error(message), { status });
const PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";

for (const status of [400, 413]) {
  test(`${status} on the first request of a turn: the rejected message leaves the history, the next one works`, async () => {
    const err = apiError(status, "messages.2.content.1.image.source.base64: the image was specified as image/jpeg but appears to be image/png");
    const { client, ui, agent } = setup([msg([text("hi")], "end_turn"), err, msg([text("ok")], "end_turn")]);
    await agent.run("first");
    const before = structuredClone(agent.messages);
    await agent.run("이 화면 봐줘", [{ media_type: "image/jpeg", data: PNG }]);
    assert.equal(client.calls.length, 2);
    assert.match(ui.ofType("error")[0].message, new RegExp(`API 오류 ${status}.*대화에서 뺐습니다`));
    assert.deepEqual(agent.messages, before, "back to the start of the turn");

    await agent.run("그냥 텍스트");
    assert.equal(ui.ofType("error").length, 1);
    const sent = client.calls[2].params.messages;
    assert.equal(sent.length, 3);
    assert.ok(!JSON.stringify(sent).includes('"image"'), "no image in the next request");
    assert.equal(sent[2].content.at(-1)!.text, "그냥 텍스트");
    assertHistoryValid(client, agent);
  });
}

test("400 after a tool round: history stays, the error points to New chat", async () => {
  const { client, ui, agent } = setup([msg([toolUse("t1", "set_track", { track: 0 })], "tool_use"), apiError(400, "messages: invalid"), msg([text("ok")], "end_turn")]);
  await agent.run("x");
  assert.equal(client.calls.length, 2);
  assert.deepEqual(agent.messages.map((m) => m.role), ["user", "assistant", "user"]);
  assert.match(ui.ofType("error")[0].message, /API 오류 400.*New chat으로 다시 시작하세요/);
  await agent.run("y");
  assert.equal(client.calls[2].params.messages.length, 4);
  assertHistoryValid(client, agent);
});

test("400 after a resumed response (no tools ran): history stays too", async () => {
  const { ui, agent } = setup([msg([text("half")], "max_tokens"), apiError(400, "messages: invalid")]);
  await agent.run("x");
  assert.deepEqual(agent.messages.map((m) => m.role), ["user", "assistant", "user"]);
  assert.match(ui.ofType("error")[0].message, /New chat/);
});

test("other API errors (529) keep the message, so '계속' can pick it up", async () => {
  const { ui, agent } = setup([apiError(529, "overloaded")]);
  await agent.run("x");
  assert.equal(agent.messages.length, 1);
  assert.doesNotMatch(ui.ofType("error")[0].message, /New chat|뺐습니다/);
});

test("401: fixed text, the message leaves the history, onAuthError is called once; sending it again works", async () => {
  const client = new FakeClient([msg([text("hi")], "end_turn"), apiError(401, "invalid x-api-key"), msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  let authErrors = 0;
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS, hooks: { onAuthError: () => authErrors++ } });
  await agent.run("first");
  const before = structuredClone(agent.messages);
  await agent.submit("템포 90");
  assert.deepEqual(ui.ofType("error").map((e) => e.message), [AUTH_ERROR]);
  assert.equal(AUTH_ERROR, "API 키가 거부되었습니다(401). 채팅 창의 API 키 버튼에서 키를 다시 넣은 뒤 메시지를 다시 보내세요.");
  assert.equal(authErrors, 1);
  assert.deepEqual(agent.messages, before);
  assert.ok(agent.history().some((h) => h.kind === "user" && h.text === "템포 90"), "the bubble stays on the page");
  await agent.submit("템포 90");
  const sent = client.calls[2].params.messages;
  assert.equal(sent.filter((m) => m.content.at(-1)!.text === "템포 90").length, 1);
  assert.equal(authErrors, 1);
  assertHistoryValid(client, agent);
});

test("401 after a tool round: the history stays closed", async () => {
  const { client, ui, agent } = setup([msg([toolUse("t1", "set_track", { track: 0 })], "tool_use"), apiError(401, "invalid x-api-key"), msg([text("ok")], "end_turn")]);
  await agent.run("x");
  assert.equal(ui.ofType("error")[0].message, AUTH_ERROR);
  assert.deepEqual(agent.messages.map((m) => m.role), ["user", "assistant", "user"]);
  await agent.run("y");
  assertHistoryValid(client, agent);
});

test("a message that holds a key is not sent, shown or logged", async () => {
  const client = new FakeClient([msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  const lines: string[] = [];
  const log = { info: (m: string) => lines.push(m), error: (m: string) => lines.push(m) };
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS, log });
  await agent.submit(`내 키는 ${FAKE_KEY} 야`);
  assert.equal(client.calls.length, 0);
  assert.equal(ui.ofType("user_message").length, 0);
  assert.deepEqual(ui.ofType("error").map((e) => e.message), [KEY_IN_MESSAGE]);
  assert.deepEqual(lines, ["user message rejected: looks like a key"]);
  assert.ok(!JSON.stringify([agent.history(), agent.messages, ui.events]).includes(FAKE_KEY));
});

test("append-only: nothing before a response changes in any later request (thinking blocks are bound to it)", async () => {
  const use = (id: string, name = "get_track") => msg([thinking(id), toolUse(id, name, { track: 0 })], "tool_use");
  const stop: Step = () => {
    setImmediate(() => agent.abort());
    return HANG;
  };
  const steps: Step[] = [
    use("t1"), msg([thinking("a"), text("one")], "end_turn"), // tool round
    msg([thinking("b"), toolUse("t2", "set_track")], "max_tokens"), msg([thinking("c"), text("two")], "end_turn"), // cut off, resumed
    apiError(400, "messages.7.content.1: image is invalid"), // rejected message, dropped
    apiError(401, "invalid x-api-key"), // refused key, dropped
    apiError(529, "overloaded"), // kept
    msg([thinking("d"), text("partial")], "refusal"), // discarded
    use("t3"), stop, // Stop during the request after a tool round
    use("t4", "delete_track"), msg([thinking("e"), text("denied")], "end_turn"), // denied call
    msg([thinking("f"), { type: "fallback", from: { model: "a" }, to: { model: "b" } }, thinking("g"), text("three")], "end_turn"),
    msg([{ type: "compaction", content: "summary" }, thinking("h"), text("four")], "end_turn"),
    msg([thinking("i"), text("five")], "end_turn"),
  ];
  const { client, ui, agent } = setup(steps);
  ui.onEvent = (ev) => {
    if (ev.type === "confirm_request") setImmediate(() => agent.confirm(ev.id, false));
  };
  for (let n = 0; client.calls.length < steps.length; n++) {
    assert.ok(n < 20);
    await agent.run(`message ${n}`, n === 2 ? [{ media_type: "image/png", data: PNG }] : undefined);
  }
  assert.equal(client.calls.length, steps.length);
  assertPrefixKept(client);
  assertHistoryValid(client, agent);
});

test("400 that names a tool after the first response: the tool list stays as it is", async () => {
  const { client, ui, agent } = setup([msg([thinking(), text("hi")], "end_turn"), apiError(400, "tools.1: get_track schema is invalid"), msg([text("ok")], "end_turn")]);
  await agent.run("x");
  await agent.run("y");
  assert.equal(client.calls.length, 2, "no retry with fewer tools");
  assert.deepEqual(agent.droppedTools, []);
  assert.match(ui.ofType("error")[0].message, /API 오류 400/);
  await agent.run("z");
  assertPrefixKept(client);
});

test("a compaction block in the history keeps the compaction parameter on every request", async () => {
  const { client, ui, agent } = setup([
    msg([{ type: "compaction", content: "summary" }, thinking(), text("hi")], "end_turn"),
    apiError(400, "messages.1.content.0: compaction block is invalid"),
    msg([text("ok")], "end_turn"),
  ]);
  await agent.run("x");
  await agent.run("y");
  assert.equal(client.calls.length, 2, "no retry without compaction");
  assert.equal(ui.ofType("error").length, 1);
  await agent.run("z");
  assert.ok(client.calls[2].params.context_management);
});

test("400 for missing data retention: says what to do, without the New chat hint", async () => {
  const { client, ui, agent } = setup([apiError(400, "400 In order to access this model, your organization or workspace must have data retention enabled.")]);
  await agent.run("x");
  assert.equal(client.calls.length, 1);
  const { message } = ui.ofType("error")[0];
  assert.ok(message.startsWith(RETENTION_ERROR));
  assert.match(message, /ABLETON_CC_MODEL=claude-opus-5-5/);
  assert.doesNotMatch(message, /New chat/);
  assert.equal(agent.messages.length, 0);
});
