import { spawn, type ChildProcess } from "node:child_process";
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";
import { closeSync, mkdirSync, openSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { errorMessage, type Logger } from "./log";

export interface LauncherConfig {
  httpPort: number;
  root: string | null;
  uv: string;
  spawn: boolean;
  tokenPath: string;
  logDir: string;
}

export const NOT_REACHABLE = "MCP server not reachable; run scripts/panel_server.sh";
export const NOT_OURS =
  "the process on the MCP port is not the ableton server (health proof mismatch); the token was not sent. Stop it or set ABLETON_CC_HTTP_PORT";

export type Health = "ok" | "down" | "impostor";

export function healthProof(token: string, nonce: string): string {
  return createHmac("sha256", token).update(`ableton-cc-health:${nonce}`).digest("hex");
}

let child: ChildProcess | null = null;

/** A process killed by a signal has a signalCode and no exitCode. */
function exited(c: ChildProcess): boolean {
  return c.exitCode !== null || c.signalCode !== null;
}

export function readToken(tokenPath: string): string {
  try {
    const t = readFileSync(tokenPath, "utf8").trim();
    if (t) return t;
  } catch {
    /* fall through */
  }
  throw new Error(`bridge token missing (${tokenPath}); run scripts/install.sh`);
}

export function mcpUrl(port: number): string {
  return `http://127.0.0.1:${port}/mcp`;
}

/**
 * GET /health?nonce=<random>, without the token. The server must answer with
 * HMAC-SHA256(token, "ableton-cc-health:" + nonce), proving it holds the token before we ever send it
 * (another local process could otherwise squat the port and collect the bearer token).
 */
export async function checkHealth(port: number, token: string, timeoutMs = 1500): Promise<Health> {
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), timeoutMs);
  const nonce = randomBytes(16).toString("hex");
  try {
    const r = await fetch(`http://127.0.0.1:${port}/health?nonce=${nonce}`, { signal: ac.signal });
    const body = (await r.json().catch(() => null)) as { proof?: unknown } | null;
    if (r.status !== 200 || !body || typeof body.proof !== "string") return "impostor";
    const expected = Buffer.from(healthProof(token, nonce), "utf8");
    const got = Buffer.from(body.proof, "utf8");
    return got.length === expected.length && timingSafeEqual(got, expected) ? "ok" : "impostor";
  } catch {
    return "down";
  } finally {
    clearTimeout(timer);
  }
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/**
 * Makes sure the MCP HTTP server answers /health. Spawns
 * `uv run --directory <root>/mcp_server ableton-cc-mcp --http --port <port> --exit-with-stdin`
 * when it does not; the server exits when our stdin pipe closes (device removed, Live quit).
 */
export async function ensureMcpServer(cfg: LauncherConfig, log: Logger, pollMs = 250, waitMs = 15000): Promise<{ spawned: boolean }> {
  const token = readToken(cfg.tokenPath);
  const first = await checkHealth(cfg.httpPort, token);
  if (first === "ok") return { spawned: false };
  if (first === "impostor") throw new Error(NOT_OURS);
  if (!cfg.spawn) throw new Error(NOT_REACHABLE);
  if (!cfg.root) throw new Error(`${NOT_REACHABLE} (ABLETON_CC_ROOT is not set; run scripts/install.sh)`);

  if (!child || exited(child) || child.killed) {
    let logFd: number | "ignore" = "ignore";
    try {
      mkdirSync(cfg.logDir, { recursive: true });
      logFd = openSync(join(cfg.logDir, "mcp-http.log"), "a", 0o600);
    } catch {
      logFd = "ignore";
    }
    const args = ["run", "--directory", join(cfg.root, "mcp_server"), "ableton-cc-mcp", "--http", "--port", String(cfg.httpPort), "--exit-with-stdin"];
    log.info(`spawning ${cfg.uv} ${args.join(" ")}`);
    try {
      const env = { ...process.env };
      delete env.ANTHROPIC_API_KEY; // the MCP server never needs it
      child = spawn(cfg.uv, args, { stdio: ["pipe", "ignore", logFd], env });
      child.on("error", (e) => log.error(`mcp server spawn error: ${errorMessage(e)}`));
      child.on("exit", (code, sig) => log.info(`mcp server exited (code ${code}, signal ${sig})`));
    } finally {
      if (typeof logFd === "number") closeSync(logFd);
    }
  }

  const deadline = Date.now() + waitMs;
  while (Date.now() < deadline) {
    await sleep(pollMs);
    const health = await checkHealth(cfg.httpPort, token);
    if (health === "ok") return { spawned: true };
    if (health === "impostor") throw new Error(NOT_OURS);
    if (child && exited(child)) {
      // Bind failure ("already running") or a crash: one last health check, then give up.
      const last = await checkHealth(cfg.httpPort, token);
      if (last === "ok") return { spawned: false };
      if (last === "impostor") throw new Error(NOT_OURS);
      break;
    }
  }
  throw new Error(NOT_REACHABLE);
}

/** true while the server this process started is running (false: none was started, or another process owns the port). */
export function spawnedServerAlive(): boolean {
  return child !== null && !exited(child);
}

/** Closes the spawned server's stdin so it shuts down (used on exit). */
export function stopSpawnedServer(): void {
  if (child && !exited(child)) {
    try {
      child.stdin?.end();
    } catch {
      /* ignore */
    }
  }
  child = null;
}
