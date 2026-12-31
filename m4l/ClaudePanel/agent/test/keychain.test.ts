import assert from "node:assert/strict";
import { execFileSync, type execFile, type spawn } from "node:child_process";
import { EventEmitter } from "node:events";
import { mkdtempSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Writable } from "node:stream";
import { test } from "node:test";
import { addLine, DEFAULT_SERVICE, isDefaultTarget, keychainTarget, PATH_RE, SecurityKeychain, type KeychainTarget } from "../src/keychain";
import { FAKE_KEY } from "./helpers";

const DEFAULT: KeychainTarget = { service: DEFAULT_SERVICE, account: "tester" };
const DEV: KeychainTarget = { service: "ableton-cc-dev", account: "tester", keychain: "/tmp/x/dev.keychain-db" };

test("addLine: one unquoted command line; anything that could end or split it throws", () => {
  assert.equal(addLine(DEFAULT, FAKE_KEY), `add-generic-password -U -s ableton-cc -a tester -w ${FAKE_KEY}`);
  assert.equal(addLine(DEV, FAKE_KEY), `add-generic-password -U -s ableton-cc-dev -a tester -w ${FAKE_KEY} /tmp/x/dev.keychain-db`);
  for (const bad of [" ", "\n", '"', "'", ";"]) {
    assert.throws(() => addLine(DEFAULT, `${FAKE_KEY}${bad}x`), /invalid key format/);
    assert.throws(() => addLine({ ...DEV, service: `a${bad}b` }, FAKE_KEY), /service/);
    assert.throws(() => addLine({ ...DEV, account: `a${bad}b` }, FAKE_KEY), /account/);
    assert.throws(() => addLine({ ...DEV, keychain: `/tmp/a${bad}b` }, FAKE_KEY), /path/);
  }
  assert.throws(() => addLine(DEFAULT, `${FAKE_KEY}\n`), "a trailing newline is not accepted either");
  assert.throws(() => addLine(DEFAULT, "short"));
  assert.throws(() => addLine({ ...DEV, keychain: "relative/path" }, FAKE_KEY));
  try {
    addLine(DEFAULT, `${FAKE_KEY} x`);
  } catch (e) {
    assert.ok(!String(e).includes(FAKE_KEY), "the error does not hold the value");
  }
});

test("keychainTarget: default item, development overrides, bad values", () => {
  assert.deepEqual(keychainTarget({}, "me"), { service: "ableton-cc", account: "me" });
  assert.equal(isDefaultTarget(keychainTarget({}, "me")), true);
  const dev = keychainTarget({ ABLETON_CC_KEYCHAIN_SERVICE: "svc", ABLETON_CC_KEYCHAIN_PATH: "/tmp/k.keychain-db" }, "me");
  assert.deepEqual(dev, { service: "svc", account: "me", keychain: "/tmp/k.keychain-db" });
  assert.equal(isDefaultTarget(dev), false);
  assert.throws(() => keychainTarget({ ABLETON_CC_KEYCHAIN_SERVICE: "a b" }, "me"));
  assert.throws(() => keychainTarget({ ABLETON_CC_KEYCHAIN_SERVICE: "" }, "me"));
  assert.throws(() => keychainTarget({ ABLETON_CC_KEYCHAIN_PATH: "rel/path" }, "me"));
  assert.throws(() => keychainTarget({ ABLETON_CC_KEYCHAIN_PATH: "/tmp/a b" }, "me"));
  assert.equal(keychainTarget({}, "홍 길동").account, "ableton-cc");
});

/** Records spawn() calls and what was written to stdin; ends with `code`, or never when code is null. */
function fakeSpawn(code: number | null) {
  const calls: Array<{ file: string; args: string[]; stdin: string; killed: boolean }> = [];
  const fn = ((file: string, args: string[]) => {
    const call = { file, args, stdin: "", killed: false };
    calls.push(call);
    const child = Object.assign(new EventEmitter(), {
      stdin: new Writable({
        write(chunk, _enc, cb) {
          call.stdin += String(chunk);
          cb();
        },
        final(cb) {
          cb();
          if (code !== null) setImmediate(() => child.emit("close", code));
        },
      }),
      kill: () => (call.killed = true),
    });
    return child;
  }) as unknown as typeof spawn;
  return { calls, fn };
}

function fakeExecFile() {
  const calls: string[][] = [];
  const fn = ((_file: string, args: string[], _opts: unknown, cb: (e: Error | null, out: string) => void) => {
    calls.push(args);
    cb(null, "");
  }) as unknown as typeof execFile;
  return { calls, fn };
}

/** DEV with a file that starts like a keychain (the fake spawn never opens it). */
function devTarget(): KeychainTarget {
  const path = join(realpathSync(mkdtempSync(join(tmpdir(), "cp-kc-"))), "fake.keychain-db");
  writeFileSync(path, "kych....");
  return { ...DEV, keychain: path };
}

test("write: the key goes through stdin only", async () => {
  const s = fakeSpawn(0);
  const target = devTarget();
  await new SecurityKeychain(target, { spawn: s.fn }).write(FAKE_KEY);
  assert.equal(s.calls.length, 1);
  assert.equal(s.calls[0].file, "/usr/bin/security");
  assert.deepEqual(s.calls[0].args, ["-i"]);
  assert.equal(s.calls[0].stdin, addLine(target, FAKE_KEY) + "\n");
  assert.ok(!s.calls[0].args.join(" ").includes(FAKE_KEY));
});

test("write: exit code and timeout reject without the value", async () => {
  const target = devTarget();
  await assert.rejects(new SecurityKeychain(target, { spawn: fakeSpawn(45).fn }).write(FAKE_KEY), { message: "security exit 45" });
  const hang = fakeSpawn(null);
  await assert.rejects(new SecurityKeychain(target, { spawn: hang.fn, timeoutMs: 20 }).write(FAKE_KEY), { message: "security timed out" });
  assert.equal(hang.calls[0].killed, true);
  const bad = fakeSpawn(0);
  await assert.rejects(new SecurityKeychain(target, { spawn: bad.fn }).write(`${FAKE_KEY} x`));
  assert.equal(bad.calls.length, 0, "a bad value starts nothing");
});

test("write: a path that is not a keychain file is refused (security would write to the login keychain)", async () => {
  const s = fakeSpawn(0);
  const dir = realpathSync(mkdtempSync(join(tmpdir(), "cp-kc-")));
  const text = join(dir, "text.keychain-db");
  writeFileSync(text, "not a keychain");
  for (const keychain of [join(dir, "missing.keychain-db"), text]) {
    await assert.rejects(new SecurityKeychain({ ...DEV, keychain }, { spawn: s.fn }).write(FAKE_KEY), { message: "keychain file not found" });
  }
  assert.equal(s.calls.length, 0);
});

test("under node --test the user's real item cannot be reached", async () => {
  assert.ok(process.env.NODE_TEST_CONTEXT, "node --test sets NODE_TEST_CONTEXT; the protection depends on it");
  const s = fakeSpawn(0);
  const x = fakeExecFile();
  const kc = new SecurityKeychain(DEFAULT, { spawn: s.fn, execFile: x.fn });
  await assert.rejects(kc.write(FAKE_KEY), /off limits/);
  await assert.rejects(kc.remove(), /off limits/);
  assert.equal(await kc.read(), null);
  assert.equal(s.calls.length + x.calls.length, 0, "no process started");
});

test("round trip in a temporary keychain file", { skip: process.platform !== "darwin" }, async (t) => {
  const dir = realpathSync(mkdtempSync(join(tmpdir(), "cp-kc-")));
  const path = join(dir, "t.keychain-db");
  const security = (...args: string[]) => execFileSync("/usr/bin/security", args, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
  const list = () => security("list-keychains", "-d", "user");
  const before = list();
  let created = false;
  try {
    if (!PATH_RE.test(path)) return t.skip(`path not usable: ${path}`);
    try {
      security("create-keychain", "-p", "test", path);
      created = true;
    } catch {
      return t.skip("security create-keychain failed");
    }
    const kc = new SecurityKeychain({ service: `ableton-cc-test-${process.pid}`, account: "tester", keychain: path });
    const a = `${FAKE_KEY}-a`;
    const b = `${FAKE_KEY}-b`;
    assert.equal(await kc.read(), null);
    await kc.write(a);
    assert.equal(await kc.read(), a);
    await kc.write(b);
    assert.equal(await kc.read(), b);
    assert.equal(await kc.remove(), true);
    assert.equal(await kc.read(), null);
    assert.equal(await kc.remove(), false);
  } finally {
    if (created) security("delete-keychain", path);
    rmSync(dir, { recursive: true, force: true });
  }
  assert.equal(list(), before, "the user's keychain search list is unchanged");
});
