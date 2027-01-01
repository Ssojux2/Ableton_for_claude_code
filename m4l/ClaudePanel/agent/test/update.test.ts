// docs/design/panel-update.md 8.1. Real git on a temporary bare origin and a clone of it; npm, node and
// install.sh are played by a fake `Run`. Nothing here touches this repository or the user's home folder.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import {
  cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, statSync, symlinkSync, writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, sep } from "node:path";
import { after, test } from "node:test";
import { nullLogger } from "../src/log";
import { maxWords } from "../src/state";
import {
  childEnv, classify, failedDevice, findTools, killActive, PHASE_DEVICE, readHandoff, RELOADED_OLD, RESTARTING_DEVICE, runUpdate, scrub,
  spawnRun, STOP_WORDS, writeHandoff,
  type Outcome, type Phase, type Run, type RunResult, type StopKey, type Tools, type UpdateDeps,
} from "../src/update";
import { FAKE_KEY } from "./helpers";

const TMP = realpathSync(mkdtempSync(join(tmpdir(), "panel-update-")));
after(() => rmSync(TMP, { recursive: true, force: true }));

const GIT = findTools({ node: null, npm: null }, TMP, process.execPath).git!;
const PANEL = "m4l/ClaudePanel";
const LOCK = `${PANEL}/agent/package-lock.json`;
const SOURCE = `${PANEL}/agent/src/main.ts`;
const BRIDGE = "remote_script/ClaudeBridge/server.py";

/** Setup git. The test process runs inside the real checkout, so the folder is required and must be a temporary one. */
function git(cwd: string, ...args: string[]): string {
  assert.ok(realpathSync(cwd).startsWith(TMP + sep), `git outside the temporary folder: ${cwd}`);
  return execFileSync(GIT, ["-c", "user.name=Test", "-c", "user.email=test@example.invalid", ...args], {
    cwd,
    encoding: "utf8",
    stdio: ["ignore", "pipe", "pipe"],
    env: { PATH: "/usr/bin:/bin", HOME: TMP, GIT_CONFIG_GLOBAL: "/dev/null", GIT_CONFIG_NOSYSTEM: "1", GIT_CEILING_DIRECTORIES: TMP },
  }).trim();
}

function put(root: string, files: Record<string, string>): void {
  for (const [rel, text] of Object.entries(files)) {
    mkdirSync(dirname(join(root, rel)), { recursive: true });
    writeFileSync(join(root, rel), text);
  }
}

function commit(root: string, message: string, files: Record<string, string>): string {
  put(root, files);
  git(root, "add", "-A");
  git(root, "commit", "-q", "-m", message);
  return git(root, "rev-parse", "HEAD");
}

interface Call {
  file: string;
  args: readonly string[];
  cwd: string;
  env: Record<string, string>;
  tools: Tools;
}
/** Every command of every test, for T20. */
const allCalls: Call[] = [];

const OK: RunResult = { code: 0, stdout: "", stderr: "", timedOut: false };
const SYNCED = { ...OK, stdout: "kept    x\nsynced  mcp_server (uv)\n" };

/** The three repositories every case starts from. Made once: a copy is much faster than a dozen git commands. */
let template: { dir: string; first: string } | null = null;
function makeTemplate(): { dir: string; first: string } {
  const dir = mkdtempSync(join(TMP, "template-"));
  const [origin, author] = [join(dir, "origin.git"), join(dir, "author")];
  mkdirSync(origin);
  git(origin, "init", "-q", "--bare", "-b", "main");
  mkdirSync(author);
  git(author, "init", "-q", "-b", "main");
  git(author, "remote", "add", "origin", origin);
  const first = commit(author, "first", {
    ".gitignore": "dist/\nnode_modules/\n",
    "README.md": "one\n",
    "scripts/install.sh": "exit 99\n",
    [`${PANEL}/Claude Panel.amxd`]: "device\n",
    [`${PANEL}/agent/package.json`]: "{}\n",
    [LOCK]: "{}\n",
    [SOURCE]: "// 1\n",
    [BRIDGE]: "# 1\n",
  });
  git(author, "push", "-q", "origin", "main");
  git(dir, "clone", "-q", origin, join(dir, "clone"));
  return { dir, first };
}

/** An origin, another clone that pushes to it, and an installed, running, up-to-date clone under test. */
class Setup {
  readonly dir = mkdtempSync(join(TMP, "case-"));
  readonly origin = join(this.dir, "origin.git");
  readonly author = join(this.dir, "author");
  readonly root = join(this.dir, "clone");
  readonly home = join(this.dir, "home");
  readonly bundle = join(this.home, "installed", "agent.js");
  readonly slot = join(this.home, "Music/Ableton/User Library/Remote Scripts/ClaudeBridge");
  readonly dist = join(this.root, PANEL, "dist/agent.js");
  readonly distInfo = join(this.root, PANEL, "dist/agent.json");
  readonly tools: Tools = { git: GIT, bash: "/bin/bash", node: "/fake/node", npm: "/fake/npm" };
  readonly first: string;
  calls: Call[] = [];
  phases: Phase[] = [];
  builds = 0;
  /** Replaces the fake's answer for one command. */
  on: { npm?: () => RunResult; build?: () => RunResult; check?: () => RunResult; install?: () => RunResult; git?: (args: readonly string[]) => RunResult | null } = {};

  constructor() {
    template ??= makeTemplate();
    this.first = template.first;
    cpSync(template.dir, this.dir, { recursive: true });
    for (const repo of [this.author, this.root]) {
      const config = join(repo, ".git/config");
      writeFileSync(config, readFileSync(config, "utf8").replaceAll(template.dir, this.dir));
    }
    put(this.root, { [`${PANEL}/agent/node_modules/esbuild/package.json`]: "{}" });
    this.writeBuild(this.first);
    mkdirSync(dirname(this.bundle), { recursive: true });
    writeFileSync(this.bundle, readFileSync(this.dist));
    mkdirSync(dirname(this.slot), { recursive: true });
    symlinkSync(join(this.root, "remote_script/ClaudeBridge"), this.slot);
  }

  writeBuild(commitId: string): void {
    put(this.root, {
      [`${PANEL}/dist/agent.js`]: `// build-${this.builds}\n`,
      [`${PANEL}/dist/agent.json`]: JSON.stringify({ commit: commitId, build: `build-${this.builds}` }),
    });
  }

  push(message: string, files: Record<string, string>): string {
    const id = commit(this.author, message, files);
    git(this.author, "push", "-q", "origin", "main");
    return id;
  }

  head(): string {
    return git(this.root, "rev-parse", "HEAD");
  }

  readonly run: Run = async (file, args, opts) => {
    const call = { file, args, cwd: opts.cwd, env: opts.env, tools: this.tools };
    this.calls.push(call);
    allCalls.push(call);
    if (file === this.tools.git) return this.on.git?.(args) ?? spawnRun(file, args, opts);
    if (file === this.tools.npm) return this.on.npm?.() ?? OK;
    if (file === this.tools.node) {
      if (this.on.build) return this.on.build();
      this.builds++;
      this.writeBuild(opts.env.ABLETON_CC_BUILD_COMMIT);
      return OK;
    }
    if (file === process.execPath) return this.on.check?.() ?? OK;
    if (file === "/bin/bash") {
      if (this.on.install) return this.on.install();
      writeFileSync(this.bundle, readFileSync(this.dist));
      return SYNCED;
    }
    throw new Error(`unexpected command ${file}`);
  };

  update(over: Partial<UpdateDeps> = {}): Promise<Outcome> {
    this.calls = [];
    this.phases = [];
    return runUpdate({
      root: this.root,
      bundlePath: this.bundle,
      runningBuild: "build-0",
      home: this.home,
      tools: this.tools,
      env: childEnv(this.home, this.tools, "uv", { ...process.env, ANTHROPIC_API_KEY: FAKE_KEY }),
      run: this.run,
      busy: () => false,
      foreignServer: async () => false,
      progress: (p) => void this.phases.push(p),
      log: nullLogger,
      secrets: [],
      ...over,
    });
  }

  /** The commands the fake answered: name and first arguments. */
  faked(): string[] {
    const names: Record<string, string> = { "/fake/npm": "npm", "/fake/node": "node", [process.execPath]: "node", "/bin/bash": "bash" };
    return this.calls.filter((c) => c.file !== this.tools.git).map((c) => [names[c.file], ...c.args].join(" "));
  }

  gitRan(name: string): boolean {
    return this.calls.some((c) => c.file === this.tools.git && c.args.includes(name));
  }

  /** What install.sh does in the checks: nothing may be left behind in the clone. */
  clean(): void {
    assert.equal(git(this.root, "status", "--porcelain", "--untracked-files=no"), "");
  }
}

const NPM_CI = "npm ci --ignore-scripts --no-audit --no-fund";
const INSTALL = "bash scripts/install.sh";

function expect<K extends Outcome["kind"]>(o: Outcome, kind: K): Extract<Outcome, { kind: K }> {
  assert.equal(o.kind, kind, JSON.stringify(o));
  assert.ok(o.device.length <= (kind === "ready" ? 35 : 42), `device line too long: ${o.device}`); // the handoff cuts at 35
  assert.match(o.device, /^[A-Za-z0-9: ·]+$/, "device line: plain words only");
  assert.equal(maxWords(o.device).join(" "), o.device, "arrives in the patch unchanged");
  return o as Extract<Outcome, { kind: K }>;
}

function expectStop(s: Setup, o: Outcome, key: string): string {
  assert.equal(expect(o, "stopped").key, key);
  assert.equal(o.device, `Not updated: ${STOP_WORDS[key as StopKey]}`);
  assert.deepEqual(s.faked(), []);
  assert.equal(s.gitRan("merge"), false);
  return o.lines.join("\n");
}

test("T1, T19: origin is one commit ahead: merge, build, check, install, restart; the clone stays clean", async () => {
  const s = new Setup();
  const next = s.push("둘째 커밋", { [SOURCE]: "// 2\n" });
  const o = expect(await s.update(), "ready");
  assert.equal(s.head(), next);
  assert.deepEqual([o.from, o.to, o.restart], [s.first, next, true]);
  assert.deepEqual(s.faked(), ["node build.mjs", `node --check ${s.dist}`, INSTALL]);
  assert.equal(s.calls.find((c) => c.file === "/fake/node")?.env.ABLETON_CC_BUILD_COMMIT, next);
  assert.deepEqual(s.phases, ["checking", "fetching", "merging", "building", "installing"]);
  assert.equal(o.device, `Updated to ${next.slice(0, 7)}`);
  assert.deepEqual(o.lines, [
    `업데이트했습니다: ${s.first.slice(0, 7)} → ${next.slice(0, 7)} (커밋 1개)`,
    `- ${next.slice(0, 7)} 둘째 커밋`,
    "대화와 세션 비용 표시는 다시 시작하면서 지워졌습니다.",
  ]);
  s.clean();
});

test("the report: five titles at most, control characters and length cut, what to do by hand", async () => {
  const s = new Setup();
  for (let i = 0; i < 6; i++) s.push(`commit ${i}`, { "README.md": `${i}\n` });
  const last = s.push(`bell\u0007 ${"긴".repeat(100)}`, {
    [`${PANEL}/Claude Panel.amxd`]: "device 2\n",
    "m4l/AVSend/AV Send.amxd": "x\n",
    "remote_script/ClaudeBridge/config.py": "x\n",
    "mcp_server/x.py": "x\n",
  });
  const o = expect(await s.update({ foreignServer: async () => true }), "ready");
  assert.equal(o.device, `Updated to ${last.slice(0, 7)} · see chat`);
  assert.match(o.lines[0], /\(커밋 7개\)$/);
  const titles = o.lines.filter((l) => /^- [0-9a-f]{7} /.test(l));
  assert.equal(titles.length, 5);
  assert.equal(Array.from(titles[0]).length, 2 + 7 + 1 + 72);
  assert.doesNotMatch(titles[0], /\u0007/);
  assert.ok(o.lines.includes("외 2개"));
  const todo = o.lines.slice(o.lines.indexOf("직접 할 일:") + 1, -1);
  const starts = ["- 패널 장치가", "- AV 장치나", "- Remote Script의 config.py", "- 패널이 띄우지 않은 MCP", "- Claude Code를"];
  assert.equal(todo.length, starts.length);
  starts.forEach((start, i) => assert.ok(todo[i].startsWith(start), todo[i]));
  assert.match(todo[2], /config\.py.*Live를 다시 시작/, "the restart line replaces the new-set line");
});

test("T2: a changed package-lock.json runs npm ci before the build", async () => {
  const s = new Setup();
  s.push("lock", { [LOCK]: '{"a":1}\n' });
  expect(await s.update(), "ready");
  assert.deepEqual(s.faked().slice(0, 2), [NPM_CI, "node build.mjs"]);
  assert.equal(s.calls.find((c) => c.file === "/fake/npm")?.cwd, join(s.root, PANEL, "agent"));
});

test("T3: no esbuild, or an unknown base commit, runs npm ci", async () => {
  const s = new Setup();
  s.push("two", { [SOURCE]: "// 2\n" });
  rmSync(join(s.root, PANEL, "agent/node_modules"), { recursive: true });
  expect(await s.update(), "ready");
  assert.equal(s.faked()[0], NPM_CI);

  for (const info of [null, "{", '{"commit":"unknown"}', `{"commit":"${s.first}-dirty"}`, `{"commit":"${"0".repeat(40)}"}`]) {
    const t = new Setup();
    const next = t.push("two", { [SOURCE]: "// 2\n" });
    if (info === null) rmSync(t.distInfo);
    else writeFileSync(t.distInfo, info);
    const o = expect(await t.update(), "ready");
    assert.equal(t.faked()[0], NPM_CI, String(info));
    assert.deepEqual([o.from, o.to], [t.first, next], "without a base the report starts at the old HEAD");
  }
});

test("npm is missing: only a problem when the dependencies are needed", async () => {
  const s = new Setup();
  const next = s.push("lock", { [LOCK]: '{"a":1}\n' });
  const o = expect(await s.update({ tools: { ...s.tools, npm: null } }), "failed");
  assert.equal(o.key, "npm");
  assert.match(o.lines[0], /npm을 찾지 못했습니다/);
  assert.ok(o.lines[0].includes(next.slice(0, 7)));
  const t = new Setup();
  t.push("two", { [SOURCE]: "// 2\n" });
  expect(await t.update({ tools: { ...t.tools, npm: null } }), "ready");
});

test("T4: everything the same: nothing but the fetch", async () => {
  const s = new Setup();
  const o = expect(await s.update(), "current");
  assert.deepEqual(s.faked(), []);
  assert.equal(s.gitRan("fetch"), true);
  assert.equal(s.gitRan("merge"), false);
  assert.equal(o.device, `Latest version · ${s.first.slice(0, 7)}`);
  assert.deepEqual(o.lines, [`이미 최신입니다(${s.first.slice(0, 7)}).`]);
});

test("T5: git pull by hand: built, installed, reported from the commit of the old build", async () => {
  const s = new Setup();
  const next = s.push("two", { [BRIDGE]: "# 2\n" });
  git(s.root, "pull", "-q", "--ff-only");
  const o = expect(await s.update(), "ready");
  assert.equal(s.gitRan("merge"), false);
  assert.deepEqual(s.faked(), ["node build.mjs", `node --check ${s.dist}`, INSTALL]);
  assert.deepEqual([o.from, o.to, o.restart], [s.first, next, true]);
  assert.ok(o.lines.includes("- Remote Script가 바뀌었습니다. Live에서 새 세트를 여세요."));
});

test("T6: built at HEAD but not installed: install only, and no claim about what changed", async () => {
  const s = new Setup();
  s.builds = 1;
  s.writeBuild(s.first);
  const o = expect(await s.update(), "ready");
  assert.deepEqual(s.faked(), [INSTALL]);
  assert.deepEqual([o.from, o.restart], [null, true]);
  assert.match(o.lines.join("\n"), /무엇이 바뀌었는지 알 수 없습니다/);
});

test("T7: restart only when the installed file is not the running build", async () => {
  const s = new Setup();
  const o = expect(await s.update({ runningBuild: "build-old" }), "ready");
  assert.equal(o.restart, true);
  assert.deepEqual(s.faked(), [INSTALL]);

  const t = new Setup();
  writeFileSync(t.bundle, "// something else\n");
  const p = expect(await t.update(), "ready");
  assert.equal(p.restart, false);
  assert.doesNotMatch(p.lines.join("\n"), /다시 시작하면서/);
});

test("T8: a running turn: no command at all", async () => {
  const s = new Setup();
  s.push("two", { [SOURCE]: "// 2\n" });
  const text = expectStop(s, await s.update({ busy: () => true }), "busy");
  assert.match(text, /대화가 진행 중/);
  assert.deepEqual([s.calls, s.phases], [[], []]);
});

test("T9: no root, no .git, a folder inside another repository, no git", async () => {
  const s = new Setup();
  expectStop(s, await s.update({ root: null }), "no_root");
  const plainDir = join(s.dir, "plain");
  mkdirSync(plainDir);
  const text = expectStop(s, await s.update({ root: plainDir }), "not_checkout");
  assert.match(text, /claude plugin update ableton-cc@ableton-cc/);
  const inner = join(s.root, "inner");
  mkdirSync(inner);
  expectStop(s, await s.update({ root: inner }), "not_checkout");
  assert.deepEqual(s.calls, []);
  mkdirSync(join(inner, ".git")); // not a repository: git goes on to the one around it
  expectStop(s, await s.update({ root: inner }), "not_checkout");
  assert.equal(s.gitRan("rev-parse"), true);
  assert.equal(s.gitRan("fetch"), false);
  expectStop(s, await s.update({ tools: { ...s.tools, git: null } }), "no_git");
  s.on.git = () => ({ code: 1, stdout: "", stderr: "xcode-select: note: No developer tools were found", timedOut: false });
  expectStop(s, await s.update(), "no_git");
});

test("T10: another branch, a detached HEAD", async () => {
  const s = new Setup();
  git(s.root, "switch", "-q", "-c", "work");
  const text = expectStop(s, await s.update(), "not_main");
  assert.match(text, /지금 브랜치는 `work`입니다/);
  assert.match(text, /git switch main/);
  assert.equal(s.gitRan("fetch"), false);
  git(s.root, "switch", "-q", "--detach");
  assert.match(expectStop(s, await s.update(), "not_main"), /^지금 브랜치가 아닌 커밋에 있습니다\./);
  assert.equal(s.gitRan("fetch"), false);
});

test("T11: changed tracked files stop it and are named; untracked files do not", async () => {
  const s = new Setup();
  const next = s.push("two", { [SOURCE]: "// 2\n" });
  put(s.root, { "README.md": "mine\n", [`${PANEL}/Claude Panel.amxd`]: "mine\n" });
  const o = await s.update();
  expectStop(s, o, "dirty");
  assert.deepEqual(o.lines.slice(1), ["README.md", `${PANEL}/Claude Panel.amxd`]);
  assert.equal(s.gitRan("fetch"), false);
  assert.equal(readFileSync(join(s.root, "README.md"), "utf8"), "mine\n");

  git(s.root, "checkout", "-q", "--", ".");
  const many = Object.fromEntries(Array.from({ length: 7 }, (_, i) => [`f${i}.txt`, "x\n"]));
  put(s.root, many);
  git(s.root, "add", "-A");
  const p = await s.update();
  expectStop(s, p, "dirty");
  assert.deepEqual([p.lines.length, p.lines.at(-1)], [7, "외 2개"]);

  git(s.root, "reset", "-q");
  expect(await s.update(), "ready");
  assert.equal(s.head(), next);
});

test("T12: the Remote Script slot: another checkout, a copy, nothing, this checkout", async () => {
  const s = new Setup();
  const other = join(s.dir, "other");
  mkdirSync(other);
  for (const target of [other, join(s.dir, "gone")]) {
    rmSync(s.slot);
    symlinkSync(target, s.slot);
    expectStop(s, await s.update(), "other_link");
    assert.equal(s.gitRan("fetch"), false);
  }
  rmSync(s.slot);
  mkdirSync(s.slot);
  const text = expectStop(s, await s.update(), "copy_install");
  assert.match(text, /install\.sh --copy/);
  assert.equal(lstatSync(s.slot).isDirectory(), true);
  rmSync(s.slot, { recursive: true });
  expect(await s.update(), "current");
  symlinkSync(join(s.root, "remote_script/ClaudeBridge"), s.slot);
  expect(await s.update(), "current");
});

test("T13: local and origin have different commits: diverged, nothing moved", async () => {
  const s = new Setup();
  s.push("theirs", { "README.md": "theirs\n" });
  commit(s.root, "mine 1", { "a.txt": "1\n" });
  const mine = commit(s.root, "mine 2", { "a.txt": "2\n" });
  const text = expectStop(s, await s.update(), "diverged");
  assert.equal(s.head(), mine);
  assert.match(text, /git reset --hard origin\/main/);
  assert.match(text, /커밋 2개/);
});

test("T14: origin's history was rewritten: diverged, HEAD and files as they were", async () => {
  const s = new Setup();
  git(s.author, "commit", "-q", "--amend", "-m", "rewritten");
  git(s.author, "push", "-q", "--force", "origin", "main");
  expectStop(s, await s.update(), "diverged");
  assert.equal(s.head(), s.first);
  assert.equal(readFileSync(join(s.root, "README.md"), "utf8"), "one\n");
  s.clean();
});

test("T15: local commits on top of origin: no merge, no reset advice, a note", async () => {
  const s = new Setup();
  const mine = commit(s.root, "mine", { "a.txt": "1\n" });
  const o = expect(await s.update(), "ready");
  assert.equal(s.gitRan("merge"), false);
  assert.equal(o.to, mine);
  assert.ok(o.lines.includes("로컬 커밋 1개가 origin에 없습니다."));
  assert.doesNotMatch(o.lines.join("\n"), /reset/);
  const again = expect(await s.update({ runningBuild: `build-${s.builds}` }), "current");
  assert.deepEqual(again.lines, [`이미 최신입니다(${mine.slice(0, 7)}). 로컬 커밋 1개가 origin에 없습니다.`]);
});

test("T16: origin is gone, or the fetch times out", async () => {
  const s = new Setup();
  rmSync(s.origin, { recursive: true });
  const o = expect(await s.update(), "failed");
  assert.equal(o.key, "fetch");
  assert.match(o.lines[0], /^origin에서 받지 못했습니다\(.*Could not read from remote repository/);
  s.on.git = (args) => (args.includes("fetch") ? { code: null, stdout: "", stderr: "x", timedOut: true } : null);
  const p = expect(await s.update(), "failed");
  assert.equal(p.key, "fetch");
  assert.match(p.lines[0], /시간 초과 60초/);
  assert.equal(s.head(), s.first);
  assert.deepEqual(s.faked(), []);
});

test("a fast-forward that git refuses leaves the clone alone; one that was cut off is not called unchanged", async () => {
  const s = new Setup();
  s.push("adds a file", { "new.txt": "theirs\n" });
  put(s.root, { "new.txt": "untracked, mine\n" });
  const o = expect(await s.update(), "failed");
  assert.equal(o.key, "merge");
  assert.match(o.lines[0], /레포는 바뀌지 않았습니다/);
  assert.equal(s.head(), s.first);
  assert.equal(readFileSync(join(s.root, "new.txt"), "utf8"), "untracked, mine\n");
  assert.deepEqual(s.faked(), []);

  s.on.git = (args) => {
    if (!args.includes("merge")) return null;
    put(s.root, { "README.md": "half written\n" });
    return { code: null, stdout: "", stderr: "", timedOut: true };
  };
  const p = expect(await s.update(), "failed");
  assert.equal(p.key, "merge");
  assert.doesNotMatch(p.lines[0], /바뀌지 않았습니다/);
  assert.match(p.lines[0], /git status/);
});

test("T17: a failed build is picked up again at the build", async () => {
  const s = new Setup();
  const next = s.push("two", { [SOURCE]: "// 2\n" });
  s.on.build = () => ({ code: 1, stdout: "", stderr: "a\nb\nc\n✘ [ERROR] broken\n", timedOut: false });
  const o = expect(await s.update(), "failed");
  assert.equal(o.key, "build");
  assert.equal(s.head(), next);
  assert.match(o.lines[0], /^빌드가 실패했습니다\(b \/ c \/ ✘ \[ERROR\] broken\)/);
  assert.ok(o.lines[0].includes(next.slice(0, 7)));
  s.on = {};
  const p = expect(await s.update(), "ready");
  assert.equal(s.gitRan("fetch"), true);
  assert.equal(s.gitRan("merge"), false);
  assert.equal(s.faked()[0], "node build.mjs");
  assert.equal(p.from, s.first);
});

test("a bundle that fails --check is not installed, also not on the next press", async () => {
  const s = new Setup();
  s.push("two", { [SOURCE]: "// 2\n" });
  s.on.check = () => ({ code: 1, stdout: "", stderr: "SyntaxError", timedOut: false });
  for (let i = 0; i < 2; i++) {
    const o = expect(await s.update(), "failed");
    assert.equal(o.key, "build");
    assert.deepEqual(s.faked(), ["node build.mjs", `node --check ${s.dist}`]);
  }
  s.on = {};
  assert.equal(expect(await s.update(), "ready").from, s.first);
});

test("T18: install.sh ends with 0 but the agent did not get here; install.sh fails", async () => {
  const s = new Setup();
  const next = s.push("two", { [SOURCE]: "// 2\n" });
  s.on.install = () => SYNCED;
  const o = expect(await s.update(), "failed");
  assert.equal(o.key, "verify");
  assert.equal(s.head(), next);
  s.on.install = () => ({ code: 1, stdout: "", stderr: "error: no\n", timedOut: false });
  const p = expect(await s.update(), "failed");
  assert.equal(p.key, "install");
  assert.deepEqual(s.faked(), [INSTALL], "the build is not repeated");
});

test("tracked files that the steps changed are reported, not reverted", async () => {
  const s = new Setup();
  s.push("lock", { [LOCK]: '{"a":1}\n' });
  s.on.npm = () => {
    put(s.root, { [LOCK]: "rewritten\n" });
    return OK;
  };
  const o = expect(await s.update(), "ready");
  assert.ok(o.lines.some((l) => l.startsWith(`- 추적 파일이 바뀌었습니다: ${LOCK}.`)));
  assert.equal(readFileSync(join(s.root, LOCK), "utf8"), "rewritten\n");
});

test("T27: uv is there but the MCP server was not synced", async () => {
  const s = new Setup();
  s.push("two", { [SOURCE]: "// 2\n" });
  const bin = join(s.dir, "bin");
  put(bin, { uv: "" });
  s.on.install = () => {
    writeFileSync(s.bundle, readFileSync(s.dist));
    return OK;
  };
  const env = childEnv(s.home, s.tools, join(bin, "uv"), {});
  const o = expect(await s.update({ env }), "ready");
  assert.match(o.lines.join("\n"), /Python 환경을 맞추지 못했습니다/);
  // Without uv install.sh has nothing to sync.
  const t = new Setup();
  t.push("two", { [SOURCE]: "// 2\n" });
  t.on.install = () => {
    writeFileSync(t.bundle, readFileSync(t.dist));
    return OK;
  };
  const p = expect(await t.update({ env: { ...env, PATH: "/usr/bin:/bin" } }), "ready");
  assert.doesNotMatch(p.lines.join("\n"), /Python 환경/);
});

test("runUpdate does not throw and keeps secrets out of the text and the log", async () => {
  const s = new Setup();
  const logged: string[] = [];
  const log = { info: (m: string) => void logged.push(m), error: (m: string) => void logged.push(m) };
  s.on.git = (args) => {
    if (args.includes("fetch")) return { code: 128, stdout: "", stderr: `fatal: unable to access 'https://me:hunter22@host/x/' ${FAKE_KEY}`, timedOut: false };
    return null;
  };
  const o = expect(await s.update({ log }), "failed");
  const text = [...o.lines, ...logged].join("\n");
  assert.match(text, /:\/\/\[redacted\]@host/);
  assert.ok(!text.includes("hunter22") && !text.includes(FAKE_KEY), text);

  const t = new Setup();
  const next = t.push("two", { [SOURCE]: "// 2\n" });
  t.on.build = () => {
    throw new Error("cannot start");
  };
  const p = expect(await t.update(), "failed");
  assert.equal(p.key, "build");
  assert.match(p.lines[0], /cannot start/);
  assert.equal(t.head(), next);
});

test("T21: classify", () => {
  const none = { panelPatch: false, otherDevices: false, bridgeConfig: false, bridge: false, server: false, claudeCode: false };
  const cases: Array<[string, Partial<typeof none>]> = [
    ["m4l/ClaudePanel/Claude Panel.amxd", { panelPatch: true }],
    ["m4l/ClaudePanel/Claude Panel.maxpat", {}],
    ["m4l/AVRender/AV Render.amxd", { otherDevices: true }],
    ["m4l/ClaudeMIDI/Claude MIDI.amxd", { otherDevices: true }],
    ["remote_script/ClaudeBridge/config.py", { bridgeConfig: true, bridge: true }],
    ["remote_script/ClaudeBridge/handlers/clips.py", { bridge: true }],
    ["remote_script/tests/test_x.py", {}],
    ["mcp_server/src/ableton_cc/server.py", { server: true, claudeCode: true }],
    ["catalog/devices.json", { server: true, claudeCode: true }],
    ["skills/setup/SKILL.md", { claudeCode: true }],
    [".claude/settings.json", { claudeCode: true }],
    [".claude-plugin/plugin.json", { claudeCode: true }],
    ["hooks/hooks.json", { claudeCode: true }],
    ["agents/session-auditor.md", { claudeCode: true }],
    [".mcp.json", { claudeCode: true }],
    ["m4l/ClaudePanel/agent/src/main.ts", {}],
    ["README.md", {}],
  ];
  for (const [path, want] of cases) assert.deepEqual(classify([path]), { ...none, ...want }, path);
  assert.deepEqual(classify([]), none);
});

test("T22: scrub removes URL credentials and keys", () => {
  assert.equal(scrub("fatal: 'https://user:secret@host/x'"), "fatal: 'https://[redacted]@host/x'");
  assert.ok(!scrub("https://user:se@cret@host/x").includes("cret"));
  assert.equal(scrub("https://host/x and git@host:x"), "https://host/x and git@host:x");
  assert.equal(scrub(`k ${FAKE_KEY}`), "k [redacted]");
  assert.equal(scrub("a topsecret1 b", ["topsecret1", null]), "a [redacted] b");
});

test("the wording of the device's update line", () => {
  assert.deepEqual(Object.values(STOP_WORDS), [
    "a chat turn is running", "repo path unknown", "git not found", "not a git checkout", "repo is not on main",
    "local file changes", "another checkout is installed", "Remote Script is a copy", "diverged from origin",
  ]);
  const progress = [...Object.values(PHASE_DEVICE), RESTARTING_DEVICE];
  assert.deepEqual(progress, ["Checking…", "Fetching…", "Merging…", "Installing deps…", "Building…", "Installing…", "Restarting…"]);
  assert.equal(failedDevice("restart"), "Update failed: restart");
  for (const text of [...progress, failedDevice("reload device")]) assert.equal(maxWords(text).join(" "), text);
});

test("T23: the handoff file is private, read once, and only while it is fresh", () => {
  const dir = join(mkdtempSync(join(TMP, "conf-")), "ableton-cc");
  const file = join(dir, "update-handoff.json");
  const now = new Date("2027-01-01T12:00:00Z");
  const h = { v: 1 as const, at: now.toISOString(), oldBuild: "old", commit: "a".repeat(40), device: "Updated to aaaaaaa · see chat", lines: ["하나", "둘"] };
  assert.equal(readHandoff(dir, "new", now), null);
  mkdirSync(dir);
  writeFileSync(file, "left over", { mode: 0o644 });
  writeHandoff(dir, h);
  assert.equal(statSync(file).mode & 0o777, 0o600);
  assert.deepEqual(readHandoff(dir, "new", now), { device: h.device, lines: h.lines });
  assert.equal(existsSync(file), false);

  writeHandoff(dir, h);
  const same = readHandoff(dir, "old", now);
  assert.equal(same?.device, "Update failed: reload device");
  assert.deepEqual(same?.lines, [RELOADED_OLD, ...h.lines]);

  writeHandoff(dir, h);
  assert.equal(readHandoff(dir, "new", new Date(now.getTime() + 3_600_001)), null);
  assert.equal(existsSync(file), false);

  for (const bad of ["{", "null", "[]", JSON.stringify({ ...h, v: 2 }), JSON.stringify({ ...h, lines: [1] }), JSON.stringify({ ...h, at: "x" })]) {
    writeFileSync(file, bad);
    assert.equal(readHandoff(dir, "new", now), null, bad);
    assert.equal(existsSync(file), false);
  }
  writeHandoff(dir, { ...h, lines: Array.from({ length: 50 }, () => "x".repeat(400)) });
  const cut = readHandoff(dir, "new", now);
  assert.deepEqual([cut?.lines.length, cut?.lines[0].length], [40, 300]);
});

/** A shell that starts a `sleep` of its own and writes its pid down. */
function sleeper(): { args: string[]; childPid: () => number; opts: { cwd: string; env: Record<string, string> } } {
  const dir = mkdtempSync(join(TMP, "run-"));
  return {
    args: ["-c", `sleep 30 & echo $! > "${dir}/pid"; echo started; wait`],
    childPid: () => Number(readFileSync(join(dir, "pid"), "utf8")),
    opts: { cwd: dir, env: { PATH: "/usr/bin:/bin" } },
  };
}

async function gone(pid: number): Promise<boolean> {
  for (let i = 0; i < 40; i++) {
    try {
      process.kill(pid, 0);
    } catch {
      return true;
    }
    await new Promise((r) => setTimeout(r, 25));
  }
  return false;
}

test("T24: spawnRun ends the whole process group on a timeout", async () => {
  const s = sleeper();
  const r = await spawnRun("/bin/sh", s.args, { ...s.opts, timeoutMs: 200 });
  assert.deepEqual([r.timedOut, r.code, r.stdout], [true, null, "started\n"]);
  assert.equal(await gone(s.childPid()), true);
});

test("T26: killActive ends what is running, and is harmless otherwise", async () => {
  killActive();
  const s = sleeper();
  const t0 = Date.now();
  const running = spawnRun("/bin/sh", s.args, { ...s.opts, timeoutMs: 30_000 });
  await new Promise((r) => setTimeout(r, 100));
  killActive();
  const r = await running;
  assert.ok(Date.now() - t0 < 1000);
  assert.deepEqual([r.code, r.timedOut], [null, false]);
  assert.equal(await gone(s.childPid()), true);
  killActive();
});

test("spawnRun: exit code, both streams, the last 64 KiB, a missing program, and no /bin/bash in tests", async () => {
  const opts = { cwd: TMP, env: { PATH: "/usr/bin:/bin", ONLY: "this" }, timeoutMs: 10_000 };
  assert.deepEqual(await spawnRun("/bin/sh", ["-c", "echo $ONLY$HOME; echo err >&2; exit 3"], opts), {
    code: 3, stdout: "this\n", stderr: "err\n", timedOut: false,
  });
  const big = await spawnRun("/bin/sh", ["-c", "head -c 200000 /dev/zero | tr '\\0' a; echo end"], opts);
  assert.equal(big.stdout.length, 64 * 1024);
  assert.ok(big.stdout.endsWith("aend\n"));
  const missing = await spawnRun("/nonexistent/program", [], opts);
  assert.equal(missing.code, null);
  assert.match(missing.stderr, /ENOENT/);
  await assert.rejects(spawnRun("/bin/bash", ["-c", "true"], opts), /off limits/);
});

test("T25: findTools and childEnv", () => {
  const only = (...paths: string[]) => (p: string) => paths.includes(p);
  const home = "/Users/me";
  const exec = "/Max/node";
  assert.deepEqual(findTools({ node: null, npm: null }, home, exec, only()), { git: null, bash: "/bin/bash", node: exec, npm: null });
  assert.deepEqual(
    findTools({ node: "/x/node", npm: "/y/npm" }, home, exec, only("/usr/local/bin/git", "/usr/local/bin/node", "/usr/local/bin/npm")),
    { git: "/usr/local/bin/git", bash: "/bin/bash", node: "/usr/local/bin/node", npm: "/usr/local/bin/npm" },
    "a setting without a file falls through to the list",
  );
  const set = findTools({ node: "/x/node", npm: null }, home, exec, only("/usr/bin/git", "/x/node", "/x/npm", "/opt/homebrew/bin/npm"));
  assert.deepEqual([set.git, set.node, set.npm], ["/usr/bin/git", "/x/node", "/x/npm"], "npm next to node comes first");
  assert.equal(findTools({ node: null, npm: null }, home, exec, only("/Users/me/.volta/bin/node")).node, "/Users/me/.volta/bin/node");

  const from = { ANTHROPIC_API_KEY: FAKE_KEY, PATH: "/evil", USER: "me", TMPDIR: "/t", GIT_DIR: "/x", NODE_OPTIONS: "-r x" };
  assert.deepEqual(childEnv(home, set, "/u/uv", from), {
    HOME: home, USER: "me", TMPDIR: "/t", PATH: "/x:/u:/usr/bin:/bin:/usr/sbin:/sbin", LC_ALL: "C", GIT_TERMINAL_PROMPT: "0", SSH_ASKPASS_REQUIRE: "never",
  });
  assert.ok(!childEnv(home, set, "uv", from).PATH.split(":").includes("."), "a bare uv adds no folder");
});

test("T20: every command of the tests above is one of the allowed ones", () => {
  assert.ok(allCalls.length > 100);
  const banned = ["reset", "stash", "checkout", "switch", "clean", "pull", "rebase", "push", "--copy", "--uninstall"];
  for (const c of allCalls) {
    const line = [c.file, ...c.args].join(" ");
    const check = c.file === process.execPath && c.args[0] === "--check";
    assert.ok(check || [c.tools.git, c.tools.node, c.tools.npm, c.tools.bash].includes(c.file), line);
    assert.equal("ANTHROPIC_API_KEY" in c.env, false);
    assert.equal(c.env.GIT_TERMINAL_PROMPT, "0");
    for (const b of banned) assert.ok(!c.args.includes(b), line);
    if (c.args.includes("fetch") || c.args.includes("merge")) assert.ok(c.args.includes("core.hooksPath=/dev/null"), line);
  }
});
