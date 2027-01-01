import { existsSync, readFileSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { isAbsolute, join, resolve } from "node:path";
import type { KeySource } from "./keys";

/** Settings only. The API key is not here: keys.ts KeyStore holds it. */
export interface Config {
  model: string;
  effort: string;
  httpPort: number;
  root: string | null;
  uv: string;
  /** ABLETON_CC_NODE / ABLETON_CC_NPM: used by the Update button; null = look in the usual places (update.ts findTools). */
  node: string | null;
  npm: string | null;
  /** Tool-loop cap per turn; 0 = none (Claude Code has none either). */
  maxIter: number;
  /** Input tokens at which the API compacts the conversation (server-side, at least 50k). */
  compactAt: number;
  fallbacks: boolean;
  /** Spawn the MCP HTTP server when /health fails (ABLETON_CC_SPAWN=0 turns it off for development). */
  spawn: boolean;
  confDir: string;
  tokenPath: string;
  logDir: string;
}

export const DEFAULT_MODEL = "claude-opus-5-6";
export const DEFAULT_EFFORT = "high";
export const EFFORTS = ["low", "medium", "high", "xhigh", "max"];
export const KEY_HELP = 'security add-generic-password -s ableton-cc -a "$USER" -w';

/** Parses `KEY=value` lines: `#` comments, blank lines, optional `export`, single/double quotes. */
export function parseEnvFile(text: string): Record<string, string> {
  const out: Record<string, string> = {};
  for (const raw of text.split(/\r?\n/)) {
    let line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    if (line.startsWith("export ")) line = line.slice(7).trim();
    const eq = line.indexOf("=");
    if (eq <= 0) continue;
    const key = line.slice(0, eq).trim();
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(key)) continue;
    let value = line.slice(eq + 1).trim();
    const q = value[0];
    if ((q === '"' || q === "'") && value.length >= 2 && value.endsWith(q)) {
      value = value.slice(1, -1);
    } else {
      const hash = value.search(/\s#/);
      if (hash >= 0) value = value.slice(0, hash).trim();
    }
    out[key] = value;
  }
  return out;
}

export interface LoadOptions {
  env?: NodeJS.ProcessEnv;
  confDir?: string;
  logDir?: string;
  /** Directory of agent.js, used to find the repo root when ABLETON_CC_ROOT is unset. */
  bundleDir?: string;
}

export const DEFAULT_COMPACT_AT = 150_000;
export const MIN_COMPACT_AT = 50_000;

function intOr(v: string | undefined, d: number): number {
  const n = v === undefined ? NaN : Number.parseInt(v, 10);
  return Number.isFinite(n) && n > 0 ? n : d;
}

function findUv(home: string): string {
  for (const p of [join(home, ".local/bin/uv"), join(home, ".cargo/bin/uv"), "/opt/homebrew/bin/uv", "/usr/local/bin/uv"]) {
    if (existsSync(p)) return p;
  }
  return "uv";
}

/** An absolute path to an existing file, or null. */
function filePath(v: string | undefined): string | null {
  if (!v || !isAbsolute(v)) return null;
  try {
    return statSync(v).isFile() ? v : null;
  } catch {
    return null;
  }
}

function guessRoot(bundleDir: string | undefined): string | null {
  if (!bundleDir) return null;
  // Repo layout: <root>/m4l/ClaudePanel/dist/agent.js
  const candidate = resolve(bundleDir, "..", "..", "..");
  return existsSync(join(candidate, "mcp_server", "pyproject.toml")) ? candidate : null;
}

/** Setting order: process env -> ~/.config/ableton-cc/env (docs/design/phase-5.md 4.7). */
export async function loadConfig(opts: LoadOptions = {}): Promise<Config> {
  const env = opts.env ?? process.env;
  const home = homedir();
  const confDir = opts.confDir ?? join(home, ".config", "ableton-cc");
  let file: Record<string, string> = {};
  try {
    file = parseEnvFile(readFileSync(join(confDir, "env"), "utf8"));
  } catch {
    file = {};
  }
  const get = (k: string): string | undefined => {
    const v = env[k] ?? file[k];
    return v === undefined || v === "" ? undefined : v;
  };

  const effort = (get("ABLETON_CC_EFFORT") ?? DEFAULT_EFFORT).toLowerCase();
  return {
    model: get("ABLETON_CC_MODEL") ?? DEFAULT_MODEL,
    effort: EFFORTS.includes(effort) ? effort : DEFAULT_EFFORT,
    httpPort: intOr(get("ABLETON_CC_HTTP_PORT"), 8765),
    root: get("ABLETON_CC_ROOT") ?? guessRoot(opts.bundleDir),
    uv: get("ABLETON_CC_UV") ?? findUv(home),
    node: filePath(get("ABLETON_CC_NODE")),
    npm: filePath(get("ABLETON_CC_NPM")),
    maxIter: intOr(get("ABLETON_CC_MAX_ITER"), 0),
    compactAt: Math.max(MIN_COMPACT_AT, intOr(get("ABLETON_CC_COMPACT_AT"), DEFAULT_COMPACT_AT)),
    fallbacks: !["0", "false", "no", "off"].includes((get("ABLETON_CC_FALLBACKS") ?? "1").toLowerCase()),
    spawn: !["0", "false", "no", "off"].includes((get("ABLETON_CC_SPAWN") ?? "1").toLowerCase()),
    confDir,
    tokenPath: join(confDir, "token"),
    logDir: opts.logDir ?? join(home, "Library", "Logs", "ableton-cc"),
  };
}

/** One-line, key-free description for logs and the Max console. */
export function describeConfig(cfg: Config, keySource: KeySource): string {
  return `model ${cfg.model} effort ${cfg.effort} key ${keySource} port ${cfg.httpPort} fallbacks ${cfg.fallbacks ? "on" : "off"} maxIter ${cfg.maxIter || "none"} compactAt ${cfg.compactAt}`;
}
