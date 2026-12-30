import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, DENIED } from "../src/agent";
import { assertHistoryValid, CFG, FakeClient, FakeMcp, FakeUi, msg, text, toolUse, TOOLS } from "./helpers";

function setup(tool: string, args: Record<string, unknown>, answer: boolean | null, opts: { confirmAllWrites?: boolean; confirmMs?: number } = {}) {
  const client = new FakeClient([msg([toolUse("tu", tool, args)], "tool_use"), msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  const mcp = new FakeMcp();
  const agent = new Agent({ client, mcp, ui, cfg: CFG, tools: TOOLS, timeouts: { confirmMs: opts.confirmMs ?? 120_000 } });
  agent.confirmAllWrites = opts.confirmAllWrites ?? false;
  ui.onEvent = (ev) => {
    if (ev.type === "confirm_request" && answer !== null) setImmediate(() => agent.confirm(ev.id, answer));
  };
  return { client, ui, mcp, agent };
}

const lastResult = (client: FakeClient) => client.calls[1].params.messages[2].content[0];

test("delete_track denied: no MCP call, is_error result", async () => {
  const { client, ui, mcp, agent } = setup("delete_track", { track: 1 }, false);
  await agent.run("Drums 트랙 지워줘");
  const req = ui.ofType("confirm_request");
  assert.equal(req.length, 1);
  assert.equal(req[0].name, "delete_track");
  assert.deepEqual(req[0].args, { track: 1 });
  assert.equal(ui.ofType("tool_call")[0].kind, "confirm");
  assert.equal(mcp.callsOf("delete_track").length, 0);
  assert.deepEqual(lastResult(client), { type: "tool_result", tool_use_id: "tu", content: DENIED, is_error: true });
  assert.equal(ui.ofType("tool_result")[0].ok, false);
  assertHistoryValid(client, agent);
});

test("delete_track approved: one MCP call", async () => {
  const { client, mcp, agent } = setup("delete_track", { track: 1 }, true);
  await agent.run("지워줘");
  assert.equal(mcp.callsOf("delete_track").length, 1);
  assert.equal(lastResult(client).is_error, undefined);
});

test("lom_set needs confirmation (policy.json)", async () => {
  const { ui, mcp, agent } = setup("lom_set", { path: "live_set", property: "tempo", value: 90 }, false);
  await agent.run("lom");
  assert.equal(ui.ofType("confirm_request").length, 1);
  assert.equal(mcp.callsOf("lom_set").length, 0);
});

test("set_track is free unless confirmAllWrites", async () => {
  const free = setup("set_track", { track: 0, volume_db: -6 }, null);
  await free.agent.run("vol");
  assert.equal(free.ui.ofType("confirm_request").length, 0);
  assert.equal(free.mcp.callsOf("set_track").length, 1);

  const gated = setup("set_track", { track: 0, volume_db: -6 }, true, { confirmAllWrites: true });
  await gated.agent.run("vol");
  assert.equal(gated.ui.ofType("confirm_request").length, 1);
  assert.equal(gated.mcp.callsOf("set_track").length, 1);
});

test("get_track is always free", async () => {
  const s = setup("get_track", { track: 0 }, null, { confirmAllWrites: true });
  await s.agent.run("read");
  assert.equal(s.ui.ofType("confirm_request").length, 0);
  assert.equal(s.mcp.callsOf("get_track").length, 1);
  assert.equal(s.ui.ofType("tool_call")[0].kind, "read");
});

test("unanswered confirm times out as denied", async () => {
  const { client, mcp, agent } = setup("delete_track", { track: 1 }, null, { confirmMs: 30 });
  await agent.run("지워줘");
  assert.equal(mcp.callsOf("delete_track").length, 0);
  assert.equal(lastResult(client).content, DENIED);
  assertHistoryValid(client, agent);
});
