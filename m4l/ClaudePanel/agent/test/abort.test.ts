import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, ABORTED } from "../src/agent";
import { assertHistoryValid, CFG, FakeClient, FakeMcp, FakeUi, HANG, msg, text, toolUse, TOOLS } from "./helpers";

test("abort during tool execution closes every tool_use; next run starts cleanly", async () => {
  const client = new FakeClient([
    msg([toolUse("a", "set_track", { track: 0 }), toolUse("b", "set_session_state", { tempo: 90 })], "tool_use"),
    msg([text("next turn")], "end_turn"),
  ]);
  const ui = new FakeUi();
  const started: string[] = [];
  const mcp = new FakeMcp({
    set_track: (_a, signal) => new Promise((_, reject) => { started.push("a"); signal?.addEventListener("abort", () => reject(new Error("cancelled"))); }),
    set_session_state: () => new Promise(() => { started.push("b"); }),
  });
  const agent = new Agent({ client, mcp, ui, cfg: CFG, tools: TOOLS });
  ui.onEvent = (ev) => {
    if (ev.type === "tool_call" && ev.id === "b") setTimeout(() => agent.abort(), 10);
  };
  await agent.run("go");
  assert.deepEqual(started.sort(), ["a", "b"]);
  assert.equal(agent.isBusy, false);
  const last = agent.messages.at(-1)!;
  assert.equal(last.role, "user");
  assert.deepEqual(last.content, [
    { type: "tool_result", tool_use_id: "a", content: ABORTED, is_error: true },
    { type: "tool_result", tool_use_id: "b", content: ABORTED, is_error: true },
  ]);
  assert.equal(client.calls.length, 1);
  assert.ok(ui.ofType("error").some((e) => /중단/.test(e.message)));

  await agent.run("again");
  assert.equal(client.calls.length, 2);
  const msgs = client.calls[1].params.messages;
  assert.equal(msgs.length, 4);
  assert.equal(msgs[3].role, "user");
  assert.equal(agent.messages.at(-1)!.role, "assistant");
  assertHistoryValid(client, agent);
});

test("abort while streaming: assistant message not recorded", async () => {
  const client = new FakeClient([HANG, msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.run("go");
  await new Promise((r) => setTimeout(r, 20));
  assert.equal(agent.isBusy, true);
  agent.abort();
  await p;
  assert.equal(agent.messages.length, 1);
  assert.equal(agent.messages[0].role, "user");
  await agent.run("again");
  assert.equal(client.calls.length, 2);
  assert.equal(agent.messages.length, 3);
  assertHistoryValid(client, agent);
});

test("abort during a pending confirm denies it without calling the tool", async () => {
  const client = new FakeClient([msg([toolUse("d", "delete_track", { track: 0 })], "tool_use"), msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  const mcp = new FakeMcp();
  const agent = new Agent({ client, mcp, ui, cfg: CFG, tools: TOOLS });
  ui.onEvent = (ev) => {
    if (ev.type === "confirm_request") setImmediate(() => agent.abort());
  };
  await agent.run("delete");
  assert.equal(mcp.callsOf("delete_track").length, 0);
  assert.equal(agent.messages.at(-1)!.content[0].is_error, true);
  await agent.run("again");
  assert.equal(client.calls.length, 2);
  assertHistoryValid(client, agent);
});

test("reset while busy clears after the turn stops", async () => {
  const client = new FakeClient([HANG]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.run("go");
  await new Promise((r) => setTimeout(r, 20));
  agent.reset();
  await p;
  assert.equal(agent.messages.length, 0);
  assert.deepEqual(agent.history(), []);
  assert.equal(agent.usageEvent().costSession, 0);
});
