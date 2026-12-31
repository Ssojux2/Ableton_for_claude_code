import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { inspect } from "node:util";
import { loadConfig } from "../src/config";
import type { KeychainLike } from "../src/keychain";
import { handleKeyMessage, KEY_CLEARED, KEY_MESSAGES, KEY_SAVED, KEY_SAVED_SHADOWED, KeyStore } from "../src/keys";
import { FileLogger } from "../src/log";
import { stateEvent } from "../src/state";
import { FAKE_KEY, PREFIX } from "./helpers";

const OLD = `${FAKE_KEY}-old`;
const NEW = `${FAKE_KEY}-new`;

/** In-memory keychain. `items`: same service, different accounts; the first one is what read() finds. */
class FakeKeychain implements KeychainLike {
  readonly calls: string[] = [];
  mode: "ok" | "reject" | "ignore" = "ok";
  /** Highest number of write() calls running at once. */
  peak = 0;
  private running = 0;
  constructor(public items: string[] = []) {}

  async read(): Promise<string | null> {
    this.calls.push("read");
    return this.items[0] ?? null;
  }
  async write(value: string): Promise<void> {
    this.calls.push("write");
    this.peak = Math.max(this.peak, ++this.running);
    await new Promise((r) => setTimeout(r, 5));
    this.running--;
    if (this.mode === "reject") throw new Error("security exit 1");
    if (this.mode === "ok") this.items[0] = value;
  }
  async remove(): Promise<boolean> {
    this.calls.push("remove");
    if (this.mode === "reject") return false;
    return this.items.shift() !== undefined;
  }
  count(name: string): number {
    return this.calls.filter((c) => c === name).length;
  }
}

function confDir(key?: string): string {
  const d = mkdtempSync(join(tmpdir(), "cp-keys-"));
  if (key) writeFileSync(join(d, "env"), `ANTHROPIC_API_KEY=${key}\n`);
  return d;
}

async function store(o: { env?: string; items?: string[]; file?: string; writable?: boolean } = {}) {
  const kc = new FakeKeychain(o.items);
  const dir = confDir(o.file);
  const keys = new KeyStore({ env: o.env ? { ANTHROPIC_API_KEY: o.env } : {}, confDir: dir, keychain: kc, writable: o.writable ?? true });
  await keys.reload();
  return { kc, keys, dir };
}

test("key order: process env -> keychain -> env file -> missing; stored follows the keychain", async () => {
  const see = async (o: Parameters<typeof store>[0]) => {
    const { keys } = await store(o);
    return [keys.source, keys.apiKey, keys.stored];
  };
  assert.deepEqual(await see({ env: FAKE_KEY, items: [OLD], file: NEW }), ["env", FAKE_KEY, true]);
  assert.deepEqual(await see({ env: FAKE_KEY, file: NEW }), ["env", FAKE_KEY, false]);
  assert.deepEqual(await see({ items: [OLD], file: NEW }), ["keychain", OLD, true]);
  assert.deepEqual(await see({ file: NEW }), ["file", NEW, false]);
  assert.deepEqual(await see({}), ["missing", null, false]);
});

test("reload picks up a key added outside (terminal, env file)", async () => {
  const { keys, kc, dir } = await store();
  writeFileSync(join(dir, "env"), `ANTHROPIC_API_KEY="${NEW}"\n`);
  await keys.reload();
  assert.deepEqual([keys.source, keys.apiKey], ["file", NEW]);
  kc.items = [OLD];
  await keys.reload();
  assert.deepEqual([keys.source, keys.apiKey, keys.stored], ["keychain", OLD, true]);
});

test("save: stored, read back and in use", async () => {
  const { keys, kc } = await store({ items: [OLD] });
  assert.deepEqual(await keys.save(`  ${NEW}\n`), { ok: true, keySource: "keychain", keyStored: true });
  assert.equal(kc.count("write"), 1);
  assert.equal(keys.apiKey, NEW, "trimmed");
  assert.equal(keys.source, "keychain");
});

test("save: bad format or a read-only store writes nothing", async () => {
  const a = await store({ items: [OLD] });
  for (const bad of ["", "short", `${NEW} x`, `${NEW}\nx`, "가".repeat(30), "a".repeat(257)]) {
    assert.deepEqual(await a.keys.save(bad), { ok: false, error: "invalid_format", keySource: "keychain", keyStored: true });
  }
  assert.equal(a.kc.count("write"), 0);
  assert.equal(a.keys.apiKey, OLD);
  const b = await store({ writable: false });
  assert.deepEqual(await b.keys.save(NEW), { ok: false, error: "write_disabled", keySource: "missing", keyStored: false });
  assert.equal((await b.keys.clear()).error, "write_disabled");
  assert.equal(b.kc.count("write") + b.kc.count("remove"), 0);
});

test("save: a failed write, a value that is not there, another item read first", async () => {
  const a = await store({ items: [OLD] });
  a.kc.mode = "reject";
  assert.deepEqual(await a.keys.save(NEW), { ok: false, error: "keychain_failed", keySource: "keychain", keyStored: true });
  assert.equal(a.keys.apiKey, OLD);

  const b = await store();
  b.kc.mode = "ignore"; // exit 0 but nothing was stored
  assert.equal((await b.keys.save(NEW)).error, "keychain_failed");
  assert.equal(b.keys.apiKey, null);

  const c = await store({ items: [OLD] });
  c.kc.mode = "ignore"; // read() still finds the old item
  assert.deepEqual(await c.keys.save(NEW), { ok: false, error: "keychain_mismatch", keySource: "keychain", keyStored: true });
  assert.equal(c.keys.apiKey, OLD, "the key in use did not change");
});

test("save with ANTHROPIC_API_KEY set: stored, but the variable stays in use", async () => {
  const { keys } = await store({ env: FAKE_KEY });
  assert.deepEqual(await keys.save(NEW), { ok: true, keySource: "env", keyStored: true });
  assert.equal(keys.apiKey, FAKE_KEY);
});

test("clear: every item of the service goes; the env file key takes over", async () => {
  const a = await store({ items: [OLD, NEW] });
  assert.deepEqual(await a.keys.clear(), { ok: true, keySource: "missing", keyStored: false });
  assert.equal(a.kc.count("remove"), 2);
  assert.equal(a.keys.apiKey, null);
  const b = await store({ items: [OLD], file: NEW });
  assert.equal((await b.keys.clear()).ok, true);
  assert.deepEqual([b.keys.source, b.keys.apiKey], ["file", NEW]);
  const c = await store({ items: [OLD] });
  c.kc.mode = "reject";
  assert.deepEqual(await c.keys.clear(), { ok: false, error: "keychain_failed", keySource: "keychain", keyStored: true });
  assert.equal(c.kc.count("remove"), 5, "gives up after five tries");
});

test("redaction: old, new, shadowed and mistyped keys, also in a logger made earlier", async () => {
  const plain = { old: "o".repeat(30), new: "n".repeat(30), file: "f".repeat(30), typo: "t".repeat(20) + " x" };
  const { keys } = await store({ items: [plain.old], file: plain.file });
  const logDir = mkdtempSync(join(tmpdir(), "cp-log-"));
  const list = keys.secrets;
  const log = new FileLogger(logDir, keys.secrets);
  await keys.save(plain.typo);
  await keys.save(plain.new);
  assert.equal(keys.secrets, list, "always the same array");
  for (const s of Object.values(plain)) {
    assert.ok(keys.secrets.includes(s));
    log.info(`leak ${s} end`);
  }
  const file = readFileSync(join(logDir, "panel.log"), "utf8");
  assert.equal(file.match(/leak \[redacted\] end/g)?.length, 4);
  for (const s of Object.values(plain)) assert.ok(!file.includes(s));

  for (let i = 0; i < 100; i++) await keys.save(`bad key ${i}`);
  assert.equal(keys.secrets.length, 64);
  assert.ok(keys.secrets.includes(plain.new), "the key in use is never dropped");
});

test("the key shows in no dump, answer or state event", async () => {
  const { keys, dir } = await store({ env: FAKE_KEY, items: [OLD], file: NEW });
  const cfg = await loadConfig({ env: {}, confDir: dir });
  const rest = { status: "ready", tools: 56, bridge: "ok" as const, busy: false, confirmAllWrites: false };
  const dumps = [
    JSON.stringify(keys),
    inspect(keys, { depth: 10, showHidden: true }),
    Object.keys(keys).join(),
    JSON.stringify(await handleKeyMessage(keys, { type: "key_set", id: "1", key: NEW }, { busy: false })),
    JSON.stringify(await handleKeyMessage(keys, { type: "key_set", id: "2", key: `${NEW} x` }, { busy: false })),
    JSON.stringify(stateEvent(cfg, { source: keys.source, stored: keys.stored, writable: keys.writable }, rest)),
  ];
  for (const d of dumps) assert.ok(!d.includes(FAKE_KEY) && !d.includes(PREFIX), d);
});

test("operations run one at a time, and a failure does not block the next", async () => {
  const { keys, kc } = await store();
  const [a, b] = await Promise.all([keys.save(OLD), keys.save(NEW)]);
  assert.ok(a.ok && b.ok);
  assert.equal(kc.peak, 1);
  assert.equal(keys.apiKey, NEW, "the last one wins");
  const read = kc.read.bind(kc);
  kc.read = async () => {
    throw new Error("boom");
  };
  await assert.rejects(keys.reload());
  kc.read = read;
  assert.equal((await keys.save(OLD)).ok, true);
});

test("handleKeyMessage: answers for key_set and key_clear", async () => {
  const set = (keys: KeyStore, key: string) => handleKeyMessage(keys, { type: "key_set", id: "7", key }, { busy: true });
  const base = { type: "key_result", id: "7" };

  const ok = await store();
  assert.deepEqual(await set(ok.keys, NEW), { ...base, op: "set", ok: true, keySource: "keychain", keyStored: true, message: KEY_SAVED });
  const env = await store({ env: FAKE_KEY });
  assert.deepEqual(await set(env.keys, NEW), { ...base, op: "set", ok: true, keySource: "env", keyStored: true, message: KEY_SAVED_SHADOWED });

  const format = await set(ok.keys, "x");
  const disabled = await set((await store({ writable: false })).keys, NEW);
  const broken = await store();
  broken.kc.mode = "reject";
  const failed = await set(broken.keys, NEW);
  const other = await store({ items: [OLD] });
  other.kc.mode = "ignore";
  const mismatch = await set(other.keys, NEW);

  const busyStore = await store({ items: [OLD] });
  const busy = await handleKeyMessage(busyStore.keys, { type: "key_clear", id: "7" }, { busy: true });
  assert.equal(busyStore.kc.count("remove"), 0);
  assert.equal(busyStore.keys.apiKey, OLD);

  for (const [ev, error, op] of [
    [format, "invalid_format", "set"],
    [disabled, "write_disabled", "set"],
    [failed, "keychain_failed", "set"],
    [mismatch, "keychain_mismatch", "set"],
    [busy, "busy", "clear"],
  ] as const) {
    assert.equal(ev.ok, false);
    assert.equal(ev.error, error);
    assert.equal(ev.op, op);
    assert.equal(ev.id, "7");
    assert.equal(ev.message, KEY_MESSAGES[error]);
  }
  const cleared = await handleKeyMessage(busyStore.keys, { type: "key_clear", id: "8" }, { busy: false });
  assert.deepEqual(cleared, { type: "key_result", id: "8", op: "clear", ok: true, keySource: "missing", keyStored: false, message: KEY_CLEARED });
});
