// The Update button (docs/design/panel-update.md): fast-forward the checkout to origin/main, rebuild the
// agent, run scripts/install.sh. main.ts starts it from the Max message `update` only; no tool and no
// WebSocket message leads here. Everything that is executed goes through `UpdateDeps.run` with fixed
// arguments plus 40-digit commits; no shell string is ever built.
import { spawn } from "node:child_process";
import { chmodSync, existsSync, lstatSync, mkdirSync, readFileSync, realpathSync, rmSync, writeFileSync } from "node:fs";
import { delimiter, dirname, isAbsolute, join, resolve } from "node:path";
import { errorMessage, redact, type Logger } from "./log";

// ------------------------------------------------------------------ running commands

export interface RunResult {
  code: number | null;
  stdout: string;
  stderr: string;
  timedOut: boolean;
}

export type Run = (
  file: string,
  args: readonly string[],
  opts: { cwd: string; env: Record<string, string>; timeoutMs: number },
) => Promise<RunResult>;

/** Only the end of stdout and stderr is kept. */
const MAX_OUTPUT = 64 * 1024;
/** A background grandchild may keep the pipes open after the command itself has ended. */
const PIPE_GRACE_MS = 2000;

/** Process group leaders started by spawnRun that have not ended yet. */
const active = new Set<number>();

function killGroup(pid: number): void {
  try {
    process.kill(-pid, "SIGKILL");
  } catch {
    /* already gone */
  }
}

/** Ends what spawnRun is running. The children are detached, so they would outlive the agent otherwise. */
export function killActive(): void {
  for (const pid of active) killGroup(pid);
}

/**
 * No shell, no stdin. The child leads its own process group: npm and install.sh start children of their own,
 * and a timeout has to end all of them.
 */
export const spawnRun: Run = async (file, args, opts) => {
  // A test must never run the real install.sh: it would re-point the user's Remote Script symlink.
  if (process.env.NODE_TEST_CONTEXT && file === "/bin/bash") throw new Error("/bin/bash is off limits in tests");
  return new Promise((done) => {
    const child = spawn(file, [...args], { cwd: opts.cwd, env: opts.env, stdio: ["ignore", "pipe", "pipe"], detached: true });
    const pid = child.pid;
    if (pid !== undefined) active.add(pid);
    const out: Record<"stdout" | "stderr", Buffer> = { stdout: Buffer.alloc(0), stderr: Buffer.alloc(0) };
    for (const name of ["stdout", "stderr"] as const) {
      child[name].on("data", (d: Buffer) => {
        out[name] = Buffer.concat([out[name], d]).subarray(-MAX_OUTPUT);
      });
    }
    let timedOut = false;
    let settled = false;
    let grace: NodeJS.Timeout | undefined;
    const timer = setTimeout(() => {
      timedOut = true;
      if (pid !== undefined) killGroup(pid);
    }, opts.timeoutMs);
    const finish = (code: number | null, error = "") => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      clearTimeout(grace);
      child.stdout.destroy();
      child.stderr.destroy();
      done({ code, stdout: out.stdout.toString("utf8"), stderr: out.stderr.toString("utf8") + error, timedOut });
    };
    child.once("error", (e) => {
      if (pid !== undefined) active.delete(pid);
      finish(null, errorMessage(e));
    });
    child.once("exit", (code) => {
      if (pid !== undefined) active.delete(pid);
      grace = setTimeout(() => finish(code), PIPE_GRACE_MS);
    });
    child.once("close", (code) => finish(code));
  });
};

// ------------------------------------------------------------------ tools and environment

export interface Tools {
  git: string | null;
  bash: string;
  node: string;
  npm: string | null;
}

/** First match of fixed places: Max gives the agent no login-shell PATH to search. */
export function findTools(
  cfg: { node: string | null; npm: string | null },
  home: string,
  execPath: string,
  exists: (path: string) => boolean = existsSync,
): Tools {
  const first = (paths: Array<string | null>) => paths.find((p): p is string => p !== null && exists(p)) ?? null;
  const node = first([cfg.node, "/opt/homebrew/bin/node", "/usr/local/bin/node", join(home, ".volta/bin/node")]) ?? execPath;
  return {
    git: first(["/usr/bin/git", "/opt/homebrew/bin/git", "/usr/local/bin/git"]),
    bash: "/bin/bash",
    node,
    npm: first([cfg.npm, join(dirname(node), "npm"), "/opt/homebrew/bin/npm", "/usr/local/bin/npm", join(home, ".volta/bin/npm")]),
  };
}

/** The whole environment of the commands. The agent's own (with ANTHROPIC_API_KEY, if set) is not inherited. */
export function childEnv(home: string, tools: Tools, uv: string, from: NodeJS.ProcessEnv): Record<string, string> {
  // install.sh finds uv with `command -v`. config.ts falls back to a bare "uv", which has no folder to add.
  const dirs = [tools.node, tools.npm, uv, tools.git].filter((p): p is string => p !== null && isAbsolute(p)).map((p) => dirname(p));
  const env: Record<string, string> = {
    HOME: home,
    PATH: [...new Set([...dirs, "/usr/bin", "/bin", "/usr/sbin", "/sbin"])].join(delimiter),
    LC_ALL: "C",
    GIT_TERMINAL_PROMPT: "0",
    SSH_ASKPASS_REQUIRE: "never",
  };
  for (const name of ["USER", "LOGNAME", "TMPDIR", "SSH_AUTH_SOCK"]) {
    const v = from[name];
    if (v) env[name] = v;
  }
  return env;
}

/** What `command -v uv` in install.sh will find. */
function onPath(env: Record<string, string>, name: string): boolean {
  return (env.PATH ?? "").split(delimiter).some((dir) => dir !== "" && existsSync(join(dir, name)));
}

// ------------------------------------------------------------------ text

/** redact() plus the credentials of a URL: git prints the origin address in its errors. */
export function scrub(text: string, secrets: Array<string | null | undefined> = []): string {
  return redact(text, secrets).replace(/:\/\/[^\s/]*@/g, "://[redacted]@");
}

/** One line of plain text, at most `max` characters. */
function plain(text: string, max: number): string {
  const line = text
    .replace(/\u001b\[[0-9;]*[A-Za-z]/g, "")
    .replace(/[\u0000-\u001f\u007f-\u009f]+/g, " ")
    .trim();
  return Array.from(line).slice(0, max).join("");
}

function lastLines(text: string, n: number): string[] {
  return text
    .split(/\r?\n/)
    .map((l) => plain(l, 300))
    .filter(Boolean)
    .slice(-n);
}

const short = (commit: string) => commit.slice(0, 7);

// ------------------------------------------------------------------ outcomes

export type Phase = "checking" | "fetching" | "merging" | "installing deps" | "building" | "installing";
export type StopKey = "busy" | "no_root" | "no_git" | "not_checkout" | "not_main" | "dirty" | "other_link" | "copy_install" | "diverged";
export type FailKey = "fetch" | "merge" | "npm" | "build" | "install" | "verify";
export type Outcome =
  | { kind: "stopped"; key: StopKey; device: string; lines: string[] }
  | { kind: "failed"; key: FailKey; device: string; lines: string[] }
  | { kind: "current"; commit: string; device: string; lines: string[] }
  | { kind: "ready"; from: string | null; to: string; restart: boolean; device: string; lines: string[] };

/** What the chat window shows while a phase runs (4.2). */
export const PHASE_TEXT: Record<Phase, string> = {
  checking: "확인하는 중…",
  fetching: "origin에서 받는 중…",
  merging: "fast-forward하는 중…",
  "installing deps": "의존성을 설치하는 중…(몇 분 걸릴 수 있습니다)",
  building: "빌드하는 중…",
  installing: "설치하는 중…",
};
export const RESTARTING = "다시 시작합니다.";
export const RESTART_FAILED = "설치는 끝났지만 에이전트가 다시 시작되지 않았습니다. 장치를 지우고 브라우저에서 다시 올리세요.";
export const RELOADED_OLD = "다시 시작했지만 옛 에이전트가 읽혔습니다. 장치를 지우고 브라우저에서 다시 올리세요.";
export const RERUN_DEV = "에이전트를 다시 실행하세요.";
export const UPDATING = "업데이트 중입니다. 끝난 뒤 다시 보내세요.";

// The update line of the device: fixed English words and a 7-digit commit. It is one line of 214 px; the longest
// text below ("Not updated: another checkout is installed") is 190 px wide.
export const PHASE_DEVICE: Record<Phase, string> = {
  checking: "Checking…",
  fetching: "Fetching…",
  merging: "Merging…",
  "installing deps": "Installing deps…",
  building: "Building…",
  installing: "Installing…",
};
export const RESTARTING_DEVICE = "Restarting…";
export const failedDevice = (what: FailKey | "restart" | "reload device") => `Update failed: ${what}`;

/** The reason after `Not updated:` on the device. */
export const STOP_WORDS: Record<StopKey, string> = {
  busy: "a chat turn is running",
  no_root: "repo path unknown",
  no_git: "git not found",
  not_checkout: "not a git checkout",
  not_main: "repo is not on main",
  dirty: "local file changes",
  other_link: "another checkout is installed",
  copy_install: "Remote Script is a copy",
  diverged: "diverged from origin",
};

const STOP_LINES: Record<Exclude<StopKey, "not_main" | "dirty" | "diverged">, string[]> = {
  busy: ["대화가 진행 중입니다. 끝나거나 Stop을 누른 뒤 Update를 다시 누르세요. 바뀐 것은 없습니다."],
  no_root: ["레포 위치를 모릅니다. 레포 폴더에서 `bash scripts/install.sh`를 실행한 뒤 장치를 다시 올리세요. 바뀐 것은 없습니다."],
  no_git: ["git을 찾지 못했습니다. 터미널에서 `xcode-select --install`을 실행하세요. 바뀐 것은 없습니다."],
  not_checkout: [
    "이 폴더는 git으로 받은 레포가 아닙니다. 버튼으로 업데이트할 수 없습니다. 바뀐 것은 없습니다.",
    "플러그인으로 설치했다면 터미널에서 아래 둘을 실행하세요.",
    "claude plugin marketplace update ableton-cc",
    "claude plugin update ableton-cc@ableton-cc",
    "그다음 Claude Code에서 `/ableton-cc:setup`을 다시 실행하세요.",
  ],
  other_link: [
    "Live의 Remote Script가 다른 폴더를 가리킵니다. 여기서 업데이트하면 그 연결이 이 레포로 바뀝니다. 이 레포를 쓰려면 레포 폴더에서 `bash scripts/install.sh`를 직접 실행한 뒤 다시 누르세요. 바뀐 것은 없습니다.",
  ],
  copy_install: [
    "Remote Script가 복사로 설치돼 있습니다. 버튼은 이 경우를 다루지 않습니다. 레포 폴더에서 아래 셋을 차례로 실행한 뒤 장치를 다시 올리세요. 바뀐 것은 없습니다.",
    "git pull",
    "npm --prefix m4l/ClaudePanel/agent run build",
    "bash scripts/install.sh --copy",
  ],
};

const FAIL_STEP: Record<"npm" | "build" | "install", string> = { npm: "의존성 설치", build: "빌드", install: "설치" };

/** Ends runUpdate early with its outcome. */
class Halt extends Error {
  constructor(readonly outcome: Outcome) {
    super(outcome.device);
  }
}

function stop(key: StopKey, lines: string[]): Halt {
  return new Halt({ kind: "stopped", key, device: `Not updated: ${STOP_WORDS[key]}`, lines });
}

function fail(key: FailKey, lines: string[]): Halt {
  return new Halt({ kind: "failed", key, device: failedDevice(key), lines });
}

/** Which kinds of files changed (4.3). */
export function classify(paths: string[]): {
  panelPatch: boolean;
  otherDevices: boolean;
  bridgeConfig: boolean;
  bridge: boolean;
  server: boolean;
  claudeCode: boolean;
} {
  const PANEL = "m4l/ClaudePanel/Claude Panel.amxd";
  const under = (...dirs: string[]) => paths.some((p) => dirs.some((d) => p.startsWith(d)));
  return {
    panelPatch: paths.includes(PANEL),
    otherDevices: paths.some((p) => p.startsWith("m4l/") && p.endsWith(".amxd") && p !== PANEL),
    bridgeConfig: paths.includes("remote_script/ClaudeBridge/config.py"),
    bridge: under("remote_script/ClaudeBridge/"),
    server: under("mcp_server/", "catalog/"),
    claudeCode: under("mcp_server/", "skills/", ".claude/", ".claude-plugin/", "hooks/", "agents/", "catalog/") || paths.includes(".mcp.json"),
  };
}

// ------------------------------------------------------------------ the update

export interface UpdateDeps {
  root: string | null;
  /** The agent.js that is running (the installed one inside Live). */
  bundlePath: string;
  /** __BUILD__ of the running agent. */
  runningBuild: string;
  home: string;
  tools: Tools;
  env: Record<string, string>;
  run: Run;
  busy: () => boolean;
  /** An MCP server that this panel did not start answers on the port. */
  foreignServer: () => Promise<boolean>;
  progress: (phase: Phase) => void;
  log: Logger;
  secrets: Array<string | null | undefined>;
}

const COMMIT_RE = /^[0-9a-f]{40}$/;
const NOHOOK = ["-c", "core.hooksPath=/dev/null"];
const REMOTE_REF = "refs/remotes/origin/main";
const AGENT_DIR = "m4l/ClaudePanel/agent";
const PACKAGE_FILES = [`${AGENT_DIR}/package-lock.json`, `${AGENT_DIR}/package.json`];

function readOrNull(path: string): Buffer | null {
  try {
    return readFileSync(path);
  } catch {
    return null;
  }
}

function realOrNull(path: string): string | null {
  try {
    return realpathSync(path);
  } catch {
    return null;
  }
}

function sameBytes(a: string, b: string): boolean {
  const x = readOrNull(a);
  const y = readOrNull(b);
  return x !== null && y !== null && x.equals(y);
}

/** Steps P2 to S8. Every step decides from the files on disk whether it is needed, so a second press resumes. Never throws. */
export async function runUpdate(d: UpdateDeps): Promise<Outcome> {
  const log = (text: string) => d.log.info(scrub(`update ${text}`, d.secrets));
  const u = new Updater(d);
  let outcome: Outcome;
  try {
    outcome = await u.start();
  } catch (e) {
    if (e instanceof Halt) outcome = e.outcome;
    else outcome = u.broken(e).outcome;
  }
  log(`end: ${outcome.device}`);
  return outcome;
}

class Updater {
  /** The step a failure is charged to. */
  private step: FailKey = "fetch";
  /** The checkout's commit: ORIG first, the new one after the fast-forward. */
  private head = "";

  constructor(private readonly d: UpdateDeps) {}

  private scrub(text: string): string {
    return scrub(text, this.d.secrets);
  }

  // ---- commands

  private async exec(label: string, file: string, args: string[], cwd: string, timeoutMs: number, extra: Record<string, string> = {}): Promise<RunResult> {
    const t0 = Date.now();
    const r = await this.d.run(file, args, { cwd, env: { ...this.d.env, ...extra }, timeoutMs });
    const last = r.code === 0 ? "" : lastLines(r.stderr, 1).join("");
    this.d.log.info(
      this.scrub(`update ${label}: ${r.timedOut ? "timed out" : `exit ${r.code}`} ${Date.now() - t0} ms${last ? ` (${last})` : ""}`),
    );
    return r;
  }

  private git(root: string, args: string[], timeoutMs = 10_000): Promise<RunResult> {
    const label = `git ${args.find((a) => !a.startsWith("-") && !a.includes("=")) ?? ""}`;
    return this.exec(label, this.d.tools.git!, ["-C", root, ...args], root, timeoutMs);
  }

  /** `<출력>` of 4.2: the end of stderr, or the timeout. */
  private output(r: RunResult, timeoutMs: number): string {
    if (r.timedOut) return `시간 초과 ${timeoutMs / 1000}초`;
    const lines = lastLines(this.scrub(r.stderr), 3);
    return lines.length ? lines.join(" / ") : `종료 코드 ${r.code ?? "없음"}`;
  }

  // ---- failures

  private fetchFailed(output: string): Halt {
    return fail("fetch", [`origin에서 받지 못했습니다(${output}). 레포는 바뀌지 않았습니다. 네트워크를 확인하고, 터미널에서 \`git fetch origin\`이 되는지 보세요.`]);
  }

  private stepFailed(key: "npm" | "build" | "install", output: string): Halt {
    return fail(key, [
      `${FAIL_STEP[key]}가 실패했습니다(${output}). 레포는 ${short(this.head)}입니다. 패널은 옛 버전으로 돕니다. 고친 뒤 Update를 다시 누르면 이 단계부터 이어서 합니다. 손으로 하려면 \`docs/panel-setup.md\` 4절을 보세요.`,
    ]);
  }

  /** Something threw that should not have (a file that cannot be read, a command that cannot be started). */
  broken(e: unknown): Halt {
    const text = plain(this.scrub(errorMessage(e)), 300);
    this.d.log.error(this.scrub(`update ${this.step} threw: ${text}`));
    if (this.step === "fetch") return this.fetchFailed(text);
    if (this.step === "merge") return this.mergeFailed(text, false);
    return this.stepFailed(this.step === "verify" ? "install" : this.step, text);
  }

  private mergeFailed(output: string, untouched: boolean): Halt {
    return fail("merge", [
      untouched
        ? `fast-forward하지 못했습니다(${output}). 레포는 바뀌지 않았습니다. 터미널에서 \`git merge --ff-only origin/main\`의 출력을 확인하세요.`
        : `fast-forward하지 못했습니다(${output}). 레포가 중간 상태일 수 있습니다. 터미널에서 \`git status\`를 확인하세요.`,
    ]);
  }

  // ---- git questions

  private async commitOf(root: string, ref: string): Promise<string> {
    const r = await this.git(root, ["rev-parse", ref]);
    const commit = r.stdout.trim();
    if (r.code !== 0 || !COMMIT_RE.test(commit)) throw this.fetchFailed(this.output(r, 10_000));
    return commit;
  }

  private async isAncestor(root: string, a: string, b: string): Promise<boolean> {
    const r = await this.git(root, ["merge-base", "--is-ancestor", a, b]);
    if (r.code !== 0 && r.code !== 1) throw this.fetchFailed(this.output(r, 10_000));
    return r.code === 0;
  }

  /** null when git could not say. */
  private async count(root: string, range: string): Promise<number | null> {
    const r = await this.git(root, ["rev-list", "--count", range]);
    return r.code === 0 && /^\d+$/.test(r.stdout.trim()) ? Number(r.stdout.trim()) : null;
  }

  /** null when git could not say. */
  private async changedPaths(root: string, from: string): Promise<string[] | null> {
    const r = await this.git(root, ["diff", "--name-only", "-z", from, "HEAD"]);
    return r.code === 0 ? r.stdout.split("\0").filter(Boolean) : null;
  }

  /** Changed tracked files; null when git could not say. */
  private async trackedChanges(root: string): Promise<string[] | null> {
    const r = await this.git(root, ["status", "--porcelain", "--untracked-files=no"]);
    if (r.code !== 0) return null;
    return r.stdout
      .split("\n")
      .filter((l) => l.trim())
      .map((l) => plain(l.slice(3).replace(/^"(.*)"$/, "$1"), 200));
  }

  // ---- steps

  async start(): Promise<Outcome> {
    const { d } = this;
    if (d.busy()) throw stop("busy", STOP_LINES.busy); // P2
    d.log.info("update start");
    d.progress("checking");
    const root = await this.preflight();
    const agentDir = join(root, AGENT_DIR);
    const dist = join(root, "m4l/ClaudePanel/dist/agent.js");
    const distInfo = join(root, "m4l/ClaudePanel/dist/agent.json");

    // S1
    d.progress("fetching");
    const fetched = await this.git(root, [...NOHOOK, "fetch", "--no-tags", "--no-recurse-submodules", "origin", `+refs/heads/main:${REMOTE_REF}`], 60_000);
    if (fetched.code !== 0) throw this.fetchFailed(this.output(fetched, 60_000));

    // S2, S3
    const orig = await this.commitOf(root, "HEAD");
    const remote = await this.commitOf(root, REMOTE_REF);
    this.head = orig;
    let ahead = 0;
    if (orig !== remote) {
      if (await this.isAncestor(root, orig, remote)) {
        await this.fastForward(root, orig, remote);
      } else {
        const local = await this.count(root, `${remote}..${orig}`);
        if (!(await this.isAncestor(root, remote, orig))) {
          throw stop("diverged", [
            "이 레포의 main이 origin/main과 갈라져 있습니다. 버튼은 fast-forward만 합니다. 바뀐 것은 없습니다.",
            `origin의 기록이 다시 쓰였고 로컬에 지킬 커밋이 없다면 터미널에서 아래 둘을 실행하세요. 로컬에만 있는 커밋 ${local ?? "?"}개와 고친 추적 파일이 사라집니다.`,
            "git fetch origin",
            "git reset --hard origin/main",
          ]);
        }
        ahead = local ?? 0;
      }
    }
    const head = this.head;
    const moved = head !== orig;
    const aheadLine = ahead ? `로컬 커밋 ${ahead}개가 origin에 없습니다.` : null;

    // S4
    this.step = "build";
    const base = await this.builtCommit(root, distInfo);
    const buildNeeded = !existsSync(dist) || base !== head;
    const running = () => readOrNull(d.bundlePath)?.includes(d.runningBuild) ?? false;
    if (!moved && !buildNeeded && sameBytes(d.bundlePath, dist) && running()) {
      const text = `이미 최신입니다(${short(head)}).${aheadLine ? ` ${aheadLine}` : ""}`;
      return { kind: "current", commit: head, device: `Latest version · ${short(head)}`, lines: [text] };
    }

    const dirtied = new Set<string>();
    const noteChanges = async () => {
      for (const f of (await this.trackedChanges(root)) ?? []) dirtied.add(f);
    };
    if (buildNeeded) {
      if (await this.depsNeeded(root, agentDir, base)) {
        await this.installDeps(agentDir); // S5
        await noteChanges();
      }
      await this.build(agentDir, dist, distInfo); // S6
    }
    const synced = await this.install(root); // S7
    await noteChanges();

    // S8: install.sh also exits 0 when it skipped the agent or copied it to another User Library.
    this.step = "verify";
    if (!sameBytes(d.bundlePath, dist)) {
      throw fail("verify", [
        "새 에이전트가 이 장치의 폴더에 들어가지 않았습니다. User Library가 기본 위치가 아니거나 장치를 다른 폴더에서 올린 경우입니다. `m4l/ClaudePanel/dist/agent.js`를 이 장치의 `.amxd`가 있는 폴더에 복사한 뒤 장치를 다시 올리세요.",
      ]);
    }

    // A build that already was at HEAD says nothing about what ran before it (an earlier press that got as far
    // as the build, a build by hand), so it is no basis for the report.
    const from = base !== null && base !== head ? base : moved ? orig : null;
    return this.report(root, { from, restart: !running(), synced, aheadLine, dirtied: [...dirtied] });
  }

  /** P3 to P9: nothing is changed here. */
  private async preflight(): Promise<string> {
    const { d } = this;
    if (!d.root) throw stop("no_root", STOP_LINES.no_root);
    const root = resolve(d.root);
    if (!existsSync(join(root, ".git"))) throw stop("not_checkout", STOP_LINES.not_checkout);
    if (!d.tools.git) throw stop("no_git", STOP_LINES.no_git);

    const top = await this.git(root, ["rev-parse", "--show-toplevel"]);
    if (top.code !== 0) {
      // /usr/bin/git is a stand-in that exists without the command line tools too.
      const key = /xcode-select|xcrun|xcodebuild/.test(top.stderr) ? "no_git" : "not_checkout";
      throw stop(key, STOP_LINES[key]);
    }
    const realRoot = realOrNull(root);
    if (realRoot === null || realOrNull(top.stdout.replace(/\r?\n$/, "")) !== realRoot) throw stop("not_checkout", STOP_LINES.not_checkout);

    const branch = await this.git(root, ["symbolic-ref", "--quiet", "--short", "HEAD"]);
    if (branch.code !== 0 && branch.code !== 1) throw this.fetchFailed(this.output(branch, 10_000));
    const name = branch.stdout.trim();
    if (branch.code === 1 || name !== "main") {
      const where = branch.code === 1 ? "지금 브랜치가 아닌 커밋에 있습니다." : `지금 브랜치는 \`${plain(name, 100)}\`입니다.`;
      throw stop("not_main", [
        `${where} 버튼은 \`main\`에서만 동작합니다. 터미널에서 \`git switch main\`을 실행한 뒤 다시 누르세요. 바뀐 것은 없습니다.`,
      ]);
    }

    const changes = await this.trackedChanges(root);
    if (changes === null) throw this.fetchFailed("git status가 실패했습니다");
    if (changes.length) {
      throw stop("dirty", [
        "추적 파일에 고친 것이 있습니다. 버튼은 이 파일을 건드리지 않습니다. 커밋하거나 되돌린 뒤 다시 누르세요. 바뀐 것은 없습니다.",
        ...changes.slice(0, 5),
        ...(changes.length > 5 ? [`외 ${changes.length - 5}개`] : []),
      ]);
    }

    // install.sh re-points a symlink to another checkout at this one, and stops at a copied folder.
    const installed = join(d.home, "Music/Ableton/User Library/Remote Scripts/ClaudeBridge");
    const stat = lstatSync(installed, { throwIfNoEntry: false });
    if (stat && !stat.isSymbolicLink()) throw stop("copy_install", STOP_LINES.copy_install);
    if (stat) {
      const target = realOrNull(installed);
      if (target === null || target !== realOrNull(join(root, "remote_script/ClaudeBridge"))) throw stop("other_link", STOP_LINES.other_link);
    }
    return root;
  }

  private async fastForward(root: string, orig: string, remote: string): Promise<void> {
    this.step = "merge";
    this.d.progress("merging");
    const r = await this.git(root, [...NOHOOK, "merge", "--ff-only", remote], 60_000);
    const now = await this.git(root, ["rev-parse", "HEAD"]);
    if (r.code === 0 && now.stdout.trim() === remote) {
      this.head = remote;
      this.d.log.info(`update ${short(orig)} -> ${short(remote)}`);
      return;
    }
    // git refuses before it touches anything, but a merge that was cut off (timeout) may have begun to write.
    const untouched = now.stdout.trim() === orig && (await this.trackedChanges(root))?.length === 0;
    throw this.mergeFailed(this.output(r, 60_000), untouched);
  }

  /** The commit dist/agent.js was built from, if this repository knows it. */
  private async builtCommit(root: string, distInfo: string): Promise<string | null> {
    let commit: unknown;
    try {
      commit = (JSON.parse(readFileSync(distInfo, "utf8")) as { commit?: unknown }).commit;
    } catch {
      return null;
    }
    if (typeof commit !== "string" || !COMMIT_RE.test(commit)) return null;
    return (await this.git(root, ["cat-file", "-e", `${commit}^{commit}`])).code === 0 ? commit : null;
  }

  private async depsNeeded(root: string, agentDir: string, base: string | null): Promise<boolean> {
    if (base === null || !existsSync(join(agentDir, "node_modules/esbuild/package.json"))) return true;
    const paths = await this.changedPaths(root, base);
    return paths === null || PACKAGE_FILES.some((f) => paths.includes(f));
  }

  private async installDeps(agentDir: string): Promise<void> {
    this.step = "npm";
    this.d.progress("installing deps");
    if (!this.d.tools.npm) {
      throw fail("npm", [
        `패널의 의존성이 바뀌었는데 npm을 찾지 못했습니다. 레포는 ${short(this.head)}입니다. 패널은 옛 버전으로 돕니다. 레포 폴더에서 \`npm --prefix m4l/ClaudePanel/agent ci\`를 실행한 뒤 Update를 다시 누르세요.`,
      ]);
    }
    const r = await this.exec("npm ci", this.d.tools.npm, ["ci", "--ignore-scripts", "--no-audit", "--no-fund"], agentDir, 300_000);
    if (r.code !== 0) throw this.stepFailed("npm", this.output(r, 300_000));
  }

  private async build(agentDir: string, dist: string, distInfo: string): Promise<void> {
    this.step = "build";
    this.d.progress("building");
    const before = readOrNull(distInfo);
    try {
      const built = await this.exec("build", this.d.tools.node, ["build.mjs"], agentDir, 120_000, { ABLETON_CC_BUILD_COMMIT: this.head });
      if (built.code !== 0) throw this.stepFailed("build", this.output(built, 120_000));
      // The Node that will load the bundle, not the one that built it.
      const checked = await this.exec("check", process.execPath, ["--check", dist], agentDir, 30_000);
      if (checked.code !== 0) throw this.stepFailed("build", this.output(checked, 30_000));
      let commit: unknown;
      try {
        commit = (JSON.parse(readFileSync(distInfo, "utf8")) as { commit?: unknown }).commit;
      } catch {
        /* reported below */
      }
      if (commit !== this.head) throw this.stepFailed("build", "dist/agent.json의 커밋이 다릅니다");
    } catch (e) {
      // build.mjs has already written the new commit when --check fails. Left there, the next press would
      // take the broken bundle for finished and install it.
      if (before) writeFileSync(distInfo, before);
      else rmSync(distInfo, { force: true });
      throw e;
    }
  }

  /** Returns false when uv is there but the MCP server's environment was not synced (install.sh still exits 0). */
  private async install(root: string): Promise<boolean> {
    this.step = "install";
    this.d.progress("installing");
    const r = await this.exec("install.sh", this.d.tools.bash, ["scripts/install.sh"], root, 180_000);
    this.d.log.info(this.scrub(`update install.sh output: ${r.stdout}`));
    if (r.code !== 0) throw this.stepFailed("install", this.output(r, 180_000));
    return !onPath(this.d.env, "uv") || r.stdout.includes("synced  mcp_server");
  }

  /** The text of 4.3. */
  private async report(
    root: string,
    s: { from: string | null; restart: boolean; synced: boolean; aheadLine: string | null; dirtied: string[] },
  ): Promise<Outcome> {
    const to = this.head;
    const paths = s.from ? await this.changedPaths(root, s.from) : null;
    const lines: string[] = [];
    if (s.from) {
      const n = await this.count(root, `${s.from}..HEAD`);
      lines.push(`업데이트했습니다: ${short(s.from)} → ${short(to)}${n === null ? "" : ` (커밋 ${n}개)`}`);
      const r = await this.git(root, ["log", "--format=%h%x09%s", "-n", "5", `${s.from}..HEAD`]);
      const titles = r.stdout.split("\n").flatMap((l) => {
        const m = /^([0-9a-f]{4,40})\t(.*)$/.exec(l);
        return m ? [`- ${short(m[1])} ${plain(this.scrub(m[2]), 72)}`] : [];
      });
      lines.push(...titles);
      if (n !== null && n > 5) lines.push(`외 ${n - 5}개`);
    } else {
      lines.push(`업데이트했습니다: ${short(to)}`);
    }
    if (paths === null) lines.push("무엇이 바뀌었는지 알 수 없습니다. 패널 장치를 다시 올리고 Live에서 새 세트를 여는 것이 안전합니다.");
    if (s.aheadLine) lines.push(s.aheadLine);

    const c = classify(paths ?? []);
    const todo: string[] = [];
    if (c.panelPatch) todo.push("패널 장치가 바뀌었습니다. 이 장치를 지우고 브라우저에서 다시 올리세요.");
    if (c.otherDevices) todo.push("AV 장치나 Claude MIDI가 바뀌었습니다. 세트에 올린 그 장치를 다시 올리세요.");
    if (c.bridgeConfig) todo.push("Remote Script의 config.py가 바뀌었습니다. Live를 다시 시작하세요.");
    else if (c.bridge) todo.push("Remote Script가 바뀌었습니다. Live에서 새 세트를 여세요.");
    if (c.server && (await this.d.foreignServer().catch(() => false))) todo.push("패널이 띄우지 않은 MCP 서버가 돌고 있습니다. 그 서버를 끄고 다시 띄우세요.");
    if (c.claudeCode) todo.push("Claude Code를 쓰고 있으면 /reload-plugins를 실행하세요.");
    if (!s.synced) todo.push("MCP 서버의 Python 환경을 맞추지 못했습니다. 레포 폴더에서 bash scripts/install.sh를 실행해 출력을 확인하세요.");
    if (s.dirtied.length) todo.push(`추적 파일이 바뀌었습니다: ${plain(s.dirtied.join(", "), 200)}. 다음 업데이트 전에 터미널에서 확인하세요.`);
    if (todo.length) lines.push("직접 할 일:", ...todo.map((t) => `- ${t}`));
    if (s.restart) lines.push("대화와 세션 비용 표시는 다시 시작하면서 지워졌습니다.");

    const device = `Updated to ${short(to)}${todo.length || paths === null ? " · see chat" : ""}`;
    return { kind: "ready", from: s.from, to, restart: s.restart, device, lines };
  }
}

// ------------------------------------------------------------------ to the page

/** Agent -> page. The page sends nothing back. */
export interface UpdateEvent {
  type: "update";
  running: boolean;
  restarting: boolean;
  lines: string[];
}

// ------------------------------------------------------------------ handoff to the next agent process

export interface Handoff {
  v: 1;
  at: string;
  oldBuild: string;
  commit: string;
  device: string;
  lines: string[];
}

const HANDOFF_FILE = "update-handoff.json";
const HANDOFF_MAX_AGE_MS = 60 * 60 * 1000;

/** The restart loses everything in memory, so the report goes through a file (mode 600). */
export function writeHandoff(confDir: string, h: Handoff): void {
  const path = join(confDir, HANDOFF_FILE);
  mkdirSync(confDir, { recursive: true });
  rmSync(path, { force: true });
  writeFileSync(path, JSON.stringify(h) + "\n", { mode: 0o600 });
  chmodSync(path, 0o600);
}

/** Reads the report once: the file is gone afterwards, whatever was in it. */
export function readHandoff(confDir: string, build: string, now: Date): { device: string; lines: string[] } | null {
  const path = join(confDir, HANDOFF_FILE);
  let text: string;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    return null;
  }
  rmSync(path, { force: true });
  let h: Partial<Record<keyof Handoff, unknown>>;
  try {
    h = JSON.parse(text) as typeof h;
  } catch {
    return null;
  }
  if (!h || typeof h !== "object" || h.v !== 1) return null;
  if (typeof h.at !== "string" || typeof h.oldBuild !== "string" || typeof h.device !== "string") return null;
  if (!Array.isArray(h.lines) || !h.lines.every((l): l is string => typeof l === "string")) return null;
  const age = now.getTime() - Date.parse(h.at);
  if (!(Math.abs(age) <= HANDOFF_MAX_AGE_MS)) return null;
  const lines = h.lines.slice(0, 40).map((l) => l.slice(0, 300));
  // The same build again: script start loaded the old agent.js.
  if (h.oldBuild === build) return { device: failedDevice("reload device"), lines: [RELOADED_OLD, ...lines] };
  return { device: h.device.slice(0, 35), lines };
}
