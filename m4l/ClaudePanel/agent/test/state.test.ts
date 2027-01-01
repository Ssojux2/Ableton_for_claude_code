import assert from "node:assert/strict";
import { test } from "node:test";
import { DETAIL_MAX, deviceState, maxWords, type DeviceInput } from "../src/state";

const READY: DeviceInput = {
  nodeOk: true,
  hasKey: true,
  phase: "ready",
  bridge: "ok",
  updating: false,
  busy: false,
  model: "claude-opus-5-6",
  effort: "high",
  tools: 56,
  notice: "",
};
const WITH_TOOLS = "claude-opus-5-6 · high · 56 tools";
const WITHOUT_TOOLS = "claude-opus-5-6 · high";

test("deviceState: one dot, label and detail line per state", () => {
  const cases: [Partial<DeviceInput>, string, string, string][] = [
    [{}, "ready", "Ready", WITH_TOOLS],
    [{ busy: true }, "busy", "Working…", WITH_TOOLS],
    [{ updating: true }, "busy", "Updating…", WITH_TOOLS],
    [{ phase: "connecting", tools: 0 }, "wait", "Connecting…", WITHOUT_TOOLS],
    [{ phase: "down", tools: 0 }, "error", "MCP server down", WITHOUT_TOOLS],
    [{ bridge: "down" }, "error", "Live bridge down", WITH_TOOLS],
    [{ hasKey: false }, "error", "No API key", WITH_TOOLS],
    [{ nodeOk: false }, "error", "Node too old", WITH_TOOLS],
  ];
  for (const [change, state, label, detail] of cases) {
    assert.deepEqual(deviceState({ ...READY, ...change }), { state, label, detail }, JSON.stringify(change));
  }
});

test("deviceState: the order when several states apply", () => {
  // Everything at once, then the winner is removed: the next one shows.
  let i: DeviceInput = { ...READY, nodeOk: false, hasKey: false, phase: "down", bridge: "down", updating: true, busy: true };
  const steps: [string, Partial<DeviceInput>][] = [
    ["Node too old", { nodeOk: true }],
    ["No API key", { hasKey: true }],
    ["MCP server down", { phase: "ready" }],
    ["Live bridge down", { phase: "connecting" }], // the bridge was not asked yet: no error
    ["Updating…", { updating: false }],
    ["Working…", { busy: false }],
    ["Connecting…", { phase: "ready", bridge: "ok" }],
  ];
  for (const [label, next] of steps) {
    assert.equal(deviceState(i).label, label);
    i = { ...i, ...next };
  }
  assert.equal(deviceState(i).label, "Ready");
});

test("deviceState: a notice ends the detail line; the tool count of an earlier connection is not shown", () => {
  assert.equal(deviceState({ ...READY, notice: "compaction off" }).detail, `${WITH_TOOLS} · compaction off`);
  assert.equal(deviceState({ ...READY, phase: "connecting", notice: "compaction off" }).detail, WITHOUT_TOOLS);
});

test("deviceState: the detail line stays on one line", () => {
  const long = deviceState({ ...READY, notice: "dropped duplicate_clip_to_arrangement" }).detail;
  assert.equal(long.length, DETAIL_MAX);
  assert.ok(long.startsWith(`${WITH_TOOLS} · dropped `) && long.endsWith("…"), long);
  const exact = "x".repeat(DETAIL_MAX - `${WITH_TOOLS} · `.length);
  assert.equal(deviceState({ ...READY, notice: exact }).detail, `${WITH_TOOLS} · ${exact}`, "a line that fits is not cut");
  assert.ok(deviceState({ ...READY, model: "m".repeat(200) }).detail.length <= DETAIL_MAX);
});

test("maxWords: Max syntax is dropped, the middle dot and the ellipsis stay", () => {
  assert.deepEqual(maxWords(WITH_TOOLS), ["claude-opus-5-6", "·", "high", "·", "56", "tools"]);
  assert.deepEqual(maxWords("Working…"), ["Working…"]);
  assert.deepEqual(maxWords('a, b; $1 {c} "d" \\e'), ["a", "b", "1", "c", "d", "e"]);
});
