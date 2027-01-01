import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { inspect } from "node:util";
import { describeConfig, loadConfig, parseEnvFile } from "../src/config";
import { FileLogger, looksLikeKey, redact } from "../src/log";
import { stateEvent } from "../src/state";
import { FAKE_KEY, PREFIX } from "./helpers";

test("parseEnvFile: quotes, comments, blank lines, export", () => {
  const env = parseEnvFile(
    [
      "# comment",
      "",
      "ABLETON_CC_ROOT=/Users/me/Ableton_CC",
      'ABLETON_CC_UV="/opt/homebrew/bin/uv"',
      "ABLETON_CC_MODEL='claude-opus-5-5'",
      "export ABLETON_CC_EFFORT=medium  # trailing comment",
      "  ABLETON_CC_HTTP_PORT = 8766  ",
      'QUOTED_HASH="a # b"',
      "not a line",
      "=nokey",
    ].join("\n"),
  );
  assert.deepEqual(env, {
    ABLETON_CC_ROOT: "/Users/me/Ableton_CC",
    ABLETON_CC_UV: "/opt/homebrew/bin/uv",
    ABLETON_CC_MODEL: "claude-opus-5-5",
    ABLETON_CC_EFFORT: "medium",
    ABLETON_CC_HTTP_PORT: "8766",
    QUOTED_HASH: "a # b",
  });
});

function confDir(body: string): string {
  const d = mkdtempSync(join(tmpdir(), "cp-conf-"));
  writeFileSync(join(d, "env"), body);
  return d;
}

test("settings: env file, defaults, limits; the config holds no key", async () => {
  const dir = confDir(`ANTHROPIC_API_KEY=${FAKE_KEY}-file\nABLETON_CC_EFFORT=xhigh\nABLETON_CC_FALLBACKS=0\n`);
  const c = await loadConfig({ env: { ANTHROPIC_API_KEY: FAKE_KEY }, confDir: dir });
  assert.equal(c.effort, "xhigh");
  assert.equal(c.fallbacks, false);
  assert.equal("apiKey" in c, false);
  assert.equal("keySource" in c, false);
  const d = await loadConfig({ env: {}, confDir: confDir("") });
  assert.equal(d.model, "claude-opus-5-6");
  assert.equal(d.effort, "high");
  assert.equal(d.httpPort, 8765);
  assert.equal(d.maxIter, 0);
  assert.equal(d.compactAt, 150_000);
  assert.equal(d.fallbacks, true);
  const e = await loadConfig({ env: { ABLETON_CC_COMPACT_AT: "1000", ABLETON_CC_MAX_ITER: "50" }, confDir: confDir("") });
  assert.equal(e.compactAt, 50_000, "the API minimum");
  assert.equal(e.maxIter, 50);
});

test("ABLETON_CC_NODE, ABLETON_CC_NPM: an absolute path to a file, or null", async () => {
  const load = async (v: string) => {
    const c = await loadConfig({ env: { ABLETON_CC_NODE: v }, confDir: confDir(`ABLETON_CC_NPM=${v}\n`) });
    return [c.node, c.npm];
  };
  assert.deepEqual(await load(process.execPath), [process.execPath, process.execPath]);
  for (const bad of ["/nonexistent/node", `${process.execPath}/node`, tmpdir(), "node", "./node", ""]) assert.deepEqual(await load(bad), [null, null], bad);
  const d = await loadConfig({ env: {}, confDir: confDir("") });
  assert.deepEqual([d.node, d.npm], [null, null]);
});

test("the key never appears in the state event, config dumps or log lines", async () => {
  const logDir = mkdtempSync(join(tmpdir(), "cp-log-"));
  const cfg = await loadConfig({ env: { ANTHROPIC_API_KEY: FAKE_KEY }, confDir: confDir(""), logDir });
  const st = stateEvent(cfg, { source: "env", stored: true, writable: true }, { status: "ready 56 tools", tools: 56, bridge: "ok", busy: false, confirmAllWrites: false });
  assert.equal(st.keySource, "env");
  assert.equal(st.keyStored, true);
  assert.equal(st.keyWritable, true);
  assert.match(st.commit, /^([0-9a-f]{40}(-dirty)?|unknown)$/);
  assert.match(st.keyHelp, /security add-generic-password -s ableton-cc/, "sent whatever the source is");
  for (const s of [JSON.stringify(st), JSON.stringify(cfg), inspect(cfg), describeConfig(cfg, "env"), Object.keys(cfg).join(",")]) {
    assert.ok(!s.includes(FAKE_KEY), s);
    assert.ok(!s.includes(PREFIX), s);
  }
  assert.match(describeConfig(cfg, "keychain"), / key keychain /);
  const lines: string[] = [];
  const log = new FileLogger(logDir, [FAKE_KEY], (l) => lines.push(l));
  log.info(`request failed with key ${FAKE_KEY}`);
  log.error(`header x-api-key: ${FAKE_KEY}`);
  log.info(describeConfig(cfg, "env"));
  const file = readFileSync(join(logDir, "panel.log"), "utf8");
  assert.ok(!file.includes(FAKE_KEY) && !file.includes(PREFIX), file);
  assert.ok(lines.every((l) => !l.includes(PREFIX)));
  assert.equal(redact(`x ${FAKE_KEY} y`), "x [redacted] y");

  const st2 = stateEvent(cfg, { source: "missing", stored: false, writable: false }, { status: "mcp down", tools: 0, bridge: "down", busy: false, confirmAllWrites: false });
  assert.equal(st2.keySource, "missing");
  assert.equal(st2.keyStored, false);
  assert.equal(st2.keyWritable, false);
  assert.match(st2.keyHelp, /security add-generic-password -s ableton-cc/);
});

test("looksLikeKey: at least 16 characters after the prefix, same answer every time", () => {
  for (let i = 0; i < 3; i++) assert.equal(looksLikeKey(`이 키 ${FAKE_KEY} 써줘`), true, "no regex state between calls");
  assert.equal(looksLikeKey(`${PREFIX}-${"a".repeat(16)}`), true);
  assert.equal(looksLikeKey(`${PREFIX}-${"a".repeat(15)}`), false);
  assert.equal(looksLikeKey(`${PREFIX}-... 로 시작하는 키`), false);
});
