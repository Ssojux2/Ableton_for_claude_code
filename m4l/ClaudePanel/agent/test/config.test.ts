import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { inspect } from "node:util";
import { describeConfig, loadConfig, parseEnvFile } from "../src/config";
import { FileLogger, redact } from "../src/log";
import { stateEvent } from "../src/state";

// Built with join() so the key prefix literal never lands in the repo or in dist-test.
const PREFIX = ["sk", "ant"].join("-");
const FAKE_KEY = [PREFIX, "api03", "FAKEFAKEFAKE", "test", "only", "0000"].join("-");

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

test("key order: process env -> keychain -> env file", async () => {
  const dir = confDir(`ANTHROPIC_API_KEY=${FAKE_KEY}-file\nABLETON_CC_EFFORT=xhigh\nABLETON_CC_FALLBACKS=0\n`);
  const a = await loadConfig({ env: { ANTHROPIC_API_KEY: FAKE_KEY }, confDir: dir, keychain: async () => FAKE_KEY + "-kc" });
  assert.equal(a.keySource, "env");
  assert.equal(a.apiKey, FAKE_KEY);
  const b = await loadConfig({ env: {}, confDir: dir, keychain: async () => FAKE_KEY + "-kc" });
  assert.equal(b.keySource, "keychain");
  const c = await loadConfig({ env: {}, confDir: dir, keychain: async () => null });
  assert.equal(c.keySource, "file");
  assert.equal(c.apiKey, FAKE_KEY + "-file");
  assert.equal(c.effort, "xhigh");
  assert.equal(c.fallbacks, false);
  const d = await loadConfig({ env: {}, confDir: confDir(""), keychain: async () => null });
  assert.equal(d.keySource, "missing");
  assert.equal(d.apiKey, null);
  assert.equal(d.model, "claude-opus-5-5");
  assert.equal(d.effort, "high");
  assert.equal(d.httpPort, 8765);
  assert.equal(d.maxIter, 0);
  assert.equal(d.compactAt, 150_000);
  assert.equal(d.fallbacks, true);
  const e = await loadConfig({ env: { ABLETON_CC_COMPACT_AT: "1000", ABLETON_CC_MAX_ITER: "50" }, confDir: confDir(""), keychain: async () => null });
  assert.equal(e.compactAt, 50_000, "the API minimum");
  assert.equal(e.maxIter, 50);
});

test("the key never appears in the state event, config dumps or log lines", async () => {
  const logDir = mkdtempSync(join(tmpdir(), "cp-log-"));
  const cfg = await loadConfig({ env: { ANTHROPIC_API_KEY: FAKE_KEY }, confDir: confDir(""), logDir, keychain: async () => null });
  const st = stateEvent(cfg, { status: "ready 56 tools", tools: 56, bridge: "ok", busy: false, confirmAllWrites: false });
  assert.equal(st.keySource, "env");
  for (const s of [JSON.stringify(st), JSON.stringify(cfg), inspect(cfg), describeConfig(cfg), Object.keys(cfg).join(",")]) {
    assert.ok(!s.includes(FAKE_KEY), s);
    assert.ok(!s.includes(PREFIX), s);
  }
  const lines: string[] = [];
  const log = new FileLogger(logDir, [cfg.apiKey], (l) => lines.push(l));
  log.info(`request failed with key ${cfg.apiKey}`);
  log.error(`header x-api-key: ${FAKE_KEY}`);
  log.info(describeConfig(cfg));
  const file = readFileSync(join(logDir, "panel.log"), "utf8");
  assert.ok(!file.includes(FAKE_KEY) && !file.includes(PREFIX), file);
  assert.ok(lines.every((l) => !l.includes(PREFIX)));
  assert.equal(redact(`x ${FAKE_KEY} y`), "x [redacted] y");

  const missing = await loadConfig({ env: {}, confDir: confDir(""), keychain: async () => null });
  const st2 = stateEvent(missing, { status: "mcp down", tools: 0, bridge: "down", busy: false, confirmAllWrites: false });
  assert.equal(st2.keySource, "missing");
  assert.match(st2.keyHelp!, /security add-generic-password -s ableton-cc/);
});
