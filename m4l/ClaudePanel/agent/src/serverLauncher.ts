import { spawn, type ChildProcess } from "node:child_process";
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

let child: ChildProcess | null = null;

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

/** GET /health with the bearer token. true only for 200. */
export async function checkHealth(port: number, token: string, timeoutMs = 1500): Promise<boolean> {
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), timeoutMs);
  try {
    const r = await fetch(`http://127.0.0.1:${port}/health`, { headers: { authorization: `Bearer ${token}` }, signal: ac.signal });
    await r.arrayBuffer().catch(() => undefined);
    return r.status === 200;
  } catch {
    return false;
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
  if (await checkHealth(cfg.httpPort, token)) return { spawned: false };
  if (!cfg.spawn) throw new Error(NOT_REACHABLE);
  if (!cfg.root) throw new Error(`${NOT_REACHABLE} (ABLETON_CC_ROOT is not set; run scripts/install.sh)`);

  if (!child || child.exitCode !== null || child.killed) {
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
    if (await checkHealth(cfg.httpPort, token)) return { spawned: true };
    if (child && child.exitCode !== null) {
      // Bind failure ("already running") or a crash: one last health check, then give up.
      if (await checkHealth(cfg.httpPort, token)) return { spawned: false };
      break;
    }
  }
  throw new Error(NOT_REACHABLE);
}

/** Closes the spawned server's stdin so it shuts down (used on exit). */
export function stopSpawnedServer(): void {
  if (child && child.exitCode === null) {
    try {
      child.stdin?.end();
    } catch {
      /* ignore */
    }
  }
  child = null;
}
