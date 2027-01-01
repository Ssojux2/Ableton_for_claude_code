import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { Agent } from "../src/agent";
import { classify, POLICY } from "../src/policy";
import { buildSystem } from "../src/prompt";
import { readSkill, SKILL_NAMES } from "../src/skills";
import { LOCAL_TOOLS, toClaudeTools } from "../src/tools";
import { CFG, FakeClient, FakeMcp, FakeUi, msg, text, toolUse, TOOLS } from "./helpers";

// dist-test/<file>.js -> repo root
const ROOT = join(__dirname, "..", "..", "..", "..");

test("toClaudeTools: input_schema, sorted, cache_control on the last tool only", () => {
  const out = toClaudeTools(TOOLS, LOCAL_TOOLS);
  const names = out.map((t) => t.name);
  assert.deepEqual(names, [...names].sort());
  assert.equal(out.length, TOOLS.length + 1);
  for (const t of out) {
    assert.equal("inputSchema" in t, false);
    assert.equal("annotations" in t, false);
    assert.equal((t.input_schema as { type?: string }).type, "object");
  }
  const st = out.find((t) => t.name === "set_track")!;
  assert.deepEqual(st.input_schema, { type: "object", properties: { track: { type: "integer" } } });
  assert.deepEqual(out.at(-1)!.cache_control, { type: "ephemeral" });
  assert.equal(out.filter((t) => t.cache_control).length, 1);
  assert.equal(JSON.stringify(toClaudeTools([...TOOLS].reverse())), JSON.stringify(out), "order-independent");
});

test("read_skill is a local tool with the seven skill names", () => {
  const rs = toClaudeTools(TOOLS).find((t) => t.name === "read_skill")!;
  const schema = rs.input_schema as { properties: { name: { enum: string[] } }; required: string[] };
  assert.deepEqual([...schema.properties.name.enum].sort(), ["ableton-compose", "ableton-instruments", "ableton-mix", "ableton-sound-design", "arrange-song", "beat-sketch", "mix-check"]);
  assert.deepEqual(schema.required, ["name"]);
  assert.equal(SKILL_NAMES.length, 7);
});

test("read_skill(mix-check) returns the SKILL.md text", () => {
  const disk = readFileSync(join(ROOT, ".claude/skills/mix-check/SKILL.md"), "utf8");
  assert.equal(readSkill("mix-check").text, disk);
  assert.equal(readSkill("mix-check").isError, false);
  assert.equal(readSkill("nope").isError, true);
});

test("read_skill through the agent runs locally, not through MCP", async () => {
  const client = new FakeClient([msg([toolUse("r", "read_skill", { name: "ableton-mix" })], "tool_use"), msg([text("ok")], "end_turn")]);
  const mcp = new FakeMcp();
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp, ui, cfg: CFG, tools: TOOLS });
  await agent.run("mix");
  assert.equal(mcp.callsOf("read_skill").length, 0);
  const res = client.calls[1].params.messages[2].content[0];
  assert.equal(res.content, readFileSync(join(ROOT, ".claude/skills/ableton-mix/SKILL.md"), "utf8"));
  assert.equal(ui.ofType("tool_call")[0].kind, "read");
});

test("policy.json matches .claude/settings.json ask; classify rules", () => {
  const settings = JSON.parse(readFileSync(join(ROOT, ".claude/settings.json"), "utf8"));
  const ask = (settings.permissions.ask as string[]).map((s) => s.replace("mcp__ableton__", "")).sort();
  assert.deepEqual([...POLICY.confirm].sort(), ask);
  assert.equal(classify({ name: "lom_call", annotations: { readOnlyHint: false, destructiveHint: false } }), "confirm");
  assert.equal(classify({ name: "whatever", annotations: { destructiveHint: true } }), "confirm");
  assert.equal(classify({ name: "get_track", annotations: { readOnlyHint: true } }), "read");
  assert.equal(classify({ name: "set_track", annotations: { readOnlyHint: false, destructiveHint: false } }), "write");
  assert.equal(classify({ name: "no_annotations" }), "write");
});

test("system prompt: fixed, has server instructions, procedure skills inline, knowledge skills by name", () => {
  const s = buildSystem("RULES-XYZ");
  assert.equal(s, buildSystem("RULES-XYZ"));
  assert.match(s, /<server_instructions>\nRULES-XYZ\n<\/server_instructions>/);
  for (const n of ["beat-sketch", "mix-check", "arrange-song"]) assert.ok(s.includes(`<skill name="${n}">`), n);
  for (const n of ["ableton-compose", "ableton-sound-design", "ableton-instruments", "ableton-mix"]) {
    assert.ok(!s.includes(`<skill name="${n}">`), n);
    assert.ok(s.includes(n), n);
  }
  assert.ok(s.includes("<session_snapshot>"));
  assert.ok(!/20\d\d-\d\d-\d\d/.test(s), "no dates in the system prompt");
});
