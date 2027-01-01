import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, COMPACT_AT, COMPACT_BETA, FALLBACK_BETA, MAX_TOKENS, echoContent } from "../src/agent";
import { PRICES } from "../src/cost";
import { assertHistoryValid, CFG, FakeClient, FakeMcp, FakeUi, msg, text, thinking, toolUse, TOOLS } from "./helpers";

function setup(steps: ConstructorParameters<typeof FakeClient>[0], cfg = CFG, mcp = new FakeMcp()) {
  const client = new FakeClient(steps);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp, ui, cfg, tools: TOOLS, instructions: "server rules" });
  return { client, ui, agent, mcp };
}

test("text -> tool_use(set_session_state) -> end_turn", async () => {
  const usage1 = { input_tokens: 1200, output_tokens: 300, cache_read_input_tokens: 5000, cache_creation_input_tokens: 9000 };
  const usage2 = { input_tokens: 400, output_tokens: 80, cache_read_input_tokens: 14000, cache_creation_input_tokens: 0 };
  const first = msg([thinking("s1"), text("템포를 100으로 바꿉니다."), toolUse("tu_1", "set_session_state", { tempo: 100 })], "tool_use", usage1);
  const second = msg([thinking("s2"), text("템포를 100으로 바꿨습니다. Cmd+Z 1번.")], "end_turn", usage2);
  const { client, ui, agent, mcp } = setup([first, second]);

  await agent.run("템포 100으로 바꿔줘");

  assert.equal(client.calls.length, 2);
  // (a) request shape
  for (const { params, headers, hasSignal } of client.calls) {
    assert.equal("thinking" in params, false, "no thinking key");
    assert.equal(params.output_config.effort, "high");
    assert.deepEqual(params.tool_choice, { type: "auto" });
    assert.equal(params.fallbacks, "default");
    assert.equal(headers?.["anthropic-beta"], `${COMPACT_BETA},${FALLBACK_BETA}`);
    assert.equal(headers?.["anthropic-beta"], "compact-2026-01-12,server-side-fallback-2026-07-01");
    assert.deepEqual(params.context_management, { edits: [{ type: "compact_20260112", trigger: { type: "input_tokens", value: COMPACT_AT } }] });
    assert.equal(hasSignal, true);
    assert.equal(params.model, "claude-opus-5-6");
    assert.equal(params.max_tokens, MAX_TOKENS);
    assert.equal(params.max_tokens, 64000);
    assert.deepEqual(params.system[0].cache_control, { type: "ephemeral" });
    const names = params.tools.map((t) => t.name);
    assert.deepEqual(names, [...names].sort());
    assert.ok(names.includes("read_skill"));
    assert.deepEqual(params.tools[params.tools.length - 1].cache_control, { type: "ephemeral" });
    assert.equal(params.tools.filter((t) => t.cache_control).length, 1);
  }
  // system and tools are byte-identical across requests (cache prefix, thinking binding)
  assert.equal(JSON.stringify(client.calls[0].params.system), JSON.stringify(client.calls[1].params.system));
  assert.equal(JSON.stringify(client.calls[0].params.tools), JSON.stringify(client.calls[1].params.tools));

  // (b) first user message = snapshot block + text
  const m0 = client.calls[0].params.messages;
  assert.equal(m0.length, 1);
  assert.equal(m0[0].role, "user");
  assert.equal(m0[0].content.length, 2);
  assert.match(String(m0[0].content[0].text), /^<session_snapshot>\n\{"tempo":120,"tracks":\[\]\}\n<\/session_snapshot>$/);
  assert.equal(m0[0].content[1].text, "템포 100으로 바꿔줘");
  assert.equal(mcp.callsOf("get_session_overview").length, 1);

  // (c) assistant content passed back unchanged (thinking included), earlier messages untouched
  assert.equal(agent.messages[1].role, "assistant");
  assert.equal(agent.messages[1].content, first.content, "same reference");
  const m1 = client.calls[1].params.messages;
  assert.deepEqual(m1.slice(0, 1), m0, "prefix unchanged");
  assert.deepEqual(m1[1].content, first.content);
  assert.equal(m1[1].content[0].type, "thinking");
  assert.equal(m1[1].content[0].signature, "s1");
  assert.equal(agent.messages.length, 4);
  assert.equal(agent.messages[3].content, second.content);

  // (d) tool results in one user message
  assert.equal(m1.length, 3);
  assert.equal(m1[2].role, "user");
  assert.deepEqual(m1[2].content, [{ type: "tool_result", tool_use_id: "tu_1", content: JSON.stringify({ ok: true, tool: "set_session_state", args: { tempo: 100 } }) }]);
  assert.deepEqual(mcp.callsOf("set_session_state"), [{ name: "set_session_state", args: { tempo: 100 } }]);

  // (e) usage events and cost
  const usage = ui.ofType("usage");
  assert.equal(usage.length, 2);
  const p = PRICES["claude-opus-5-6"];
  const cost = (u: typeof usage1) =>
    (u.input_tokens * p.input + u.output_tokens * p.output + u.cache_read_input_tokens * p.cacheRead + u.cache_creation_input_tokens * p.cacheWrite) / 1e6;
  assert.equal(usage[0].costTurn!.toFixed(6), cost(usage1).toFixed(6));
  assert.equal(usage[1].costTurn!.toFixed(6), (cost(usage1) + cost(usage2)).toFixed(6));
  assert.equal(usage[1].costSession!.toFixed(6), (cost(usage1) + cost(usage2)).toFixed(6));
  assert.deepEqual(usage[1].turn, { input: 1600, output: 380, cacheRead: 19000, cacheWrite: 9000 });

  // UI stream
  const types = ui.events.map((e) => e.type);
  assert.deepEqual(types.filter((t) => t !== "assistant_delta"), ["user_message", "usage", "assistant_done", "tool_call", "tool_result", "usage", "assistant_done"]);
  assert.equal(ui.ofType("tool_call")[0].kind, "write");
  assert.equal(ui.ofType("error").length, 0);
  assert.equal(agent.isBusy, false);

  // second turn: history is appended to, never rewritten
  const before = structuredClone(agent.messages);
  await agent.run("고마워");
  assert.deepEqual(agent.messages.slice(0, before.length), before);
  assert.deepEqual(ui.ofType("usage").at(-1)!.turn, { input: 400, output: 80, cacheRead: 14000, cacheWrite: 0 });
});

test("parallel tool_use: results in tool_use order in one user message", async () => {
  const first = msg([toolUse("a", "get_track", { track: 0 }), toolUse("b", "get_track", { track: 1 }), toolUse("c", "set_track", { track: 2 })], "tool_use");
  const mcp = new FakeMcp({
    get_track: async (args) => {
      await new Promise((r) => setTimeout(r, args.track === 0 ? 30 : 1)); // first finishes last
      return { text: `track ${args.track}`, isError: false };
    },
    set_track: () => ({ text: "boom", isError: true }),
  });
  const { client, agent } = setup([first, msg([text("done")], "end_turn")], CFG, mcp);
  await agent.run("트랙 보기");
  const results = client.calls[1].params.messages[2];
  assert.equal(client.calls[1].params.messages.length, 3);
  assert.deepEqual(results.content, [
    { type: "tool_result", tool_use_id: "a", content: "track 0" },
    { type: "tool_result", tool_use_id: "b", content: "track 1" },
    { type: "tool_result", tool_use_id: "c", content: "boom", is_error: true },
  ]);
});

test("fallbacks off: no fallbacks key, only the compaction beta", async () => {
  const { client, agent } = setup([msg([text("hi")], "end_turn")], { ...CFG, fallbacks: false, effort: "medium" });
  await agent.run("hi");
  assert.equal("fallbacks" in client.calls[0].params, false);
  assert.deepEqual(client.calls[0].headers, { "anthropic-beta": COMPACT_BETA });
  assert.equal(client.calls[0].params.output_config.effort, "medium");
});

test("snapshot failure and truncation", async () => {
  const mcp = new FakeMcp({ get_session_overview: () => { throw new Error("bridge offline"); } });
  const { client, agent } = setup([msg([text("ok")], "end_turn")], CFG, mcp);
  await agent.run("hi");
  assert.match(String(client.calls[0].params.messages[0].content[0].text), /unavailable: bridge offline/);

  const big = new FakeMcp({ get_session_overview: () => ({ text: "x".repeat(9000), isError: false }) });
  const s2 = setup([msg([text("ok")], "end_turn")], CFG, big);
  await s2.agent.run("hi");
  const snap = String(s2.client.calls[0].params.messages[0].content[0].text);
  assert.ok(snap.length < 4200, `snapshot ${snap.length} chars`);
});

test("schema 400 naming a tool: dropped and retried once", async () => {
  const err = Object.assign(new Error("tools.3.custom.input_schema: JSON schema is invalid"), { status: 400 });
  const { client, agent, ui } = setup([err, msg([text("ok")], "end_turn")]);
  const dropped = client.calls; // filled during run
  await agent.run("hi");
  assert.equal(dropped.length, 2);
  const firstNames = client.calls[0].params.tools.map((t) => t.name);
  const secondNames = client.calls[1].params.tools.map((t) => t.name);
  assert.equal(secondNames.length, firstNames.length - 1);
  assert.deepEqual(agent.droppedTools, [firstNames[3]]);
  assert.ok(!secondNames.includes(firstNames[3]));
  assert.ok(client.calls[1].params.tools.at(-1)!.cache_control);
  assert.equal(ui.ofType("error").length, 0);
});

test("busy: second run is refused", async () => {
  let release!: () => void;
  const gate = new Promise<void>((r) => (release = r));
  const mcp = new FakeMcp({ get_session_overview: async () => { await gate; return { text: "{}", isError: false }; } });
  const { agent, ui, client } = setup([msg([text("ok")], "end_turn")], CFG, mcp);
  const p = agent.run("one");
  await agent.run("two");
  assert.equal(ui.ofType("error").length, 1);
  release();
  await p;
  assert.equal(client.calls.length, 1);
});

test("fallback echo: non-text blocks before the last fallback block are not echoed", () => {
  const content = [thinking("x"), text("partial"), toolUse("t", "get_track"), { type: "fallback", from: { model: "a" }, to: { model: "b" } }, thinking("y"), text("final")];
  const out = echoContent(content);
  assert.deepEqual(out.map((b) => b.type), ["text", "fallback", "thinking", "text"]);
  // Two handovers after a compaction: the docs keep every fallback block in place; the compaction block stands for the turns before it.
  const hop = { type: "fallback", from: { model: "a" }, to: { model: "b" } };
  const hops = [{ type: "compaction", content: "s" }, thinking("x"), text("p"), hop, { type: "connector_text" }, toolUse("t", "get_track"), hop, thinking(""), text("final")];
  assert.deepEqual(echoContent(hops).map((b) => b.type), ["compaction", "text", "fallback", "fallback", "thinking", "text"]);
  const plain = [thinking("x"), text("a")];
  assert.equal(echoContent(plain), plain);
});

test("mid-output fallback: a tool_use dropped from the history is not executed either", async () => {
  const first = msg(
    [
      thinking("old"),
      toolUse("t_old", "set_track", { track: 0 }),
      { type: "fallback", from: { model: "a" }, to: { model: "b" } },
      text("다시 합니다"),
      toolUse("t_new", "set_track", { track: 1 }),
    ],
    "tool_use",
  );
  const { client, agent, mcp, ui } = setup([first, msg([text("done")], "end_turn")]);
  await agent.run("go");
  assert.deepEqual(mcp.callsOf("set_track"), [{ name: "set_track", args: { track: 1 } }]);
  assert.deepEqual(ui.ofType("tool_call").map((e) => e.id), ["t_new"]);
  assertHistoryValid(client, agent);
});
