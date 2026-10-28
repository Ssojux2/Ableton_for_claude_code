import { existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { readKeychain } from "./keychain";

export type KeySource = "env" | "keychain" | "file" | "missing";

export interface Config {
  /** Non-enumerable: JSON.stringify / Object.keys / util.inspect never show it. */
  readonly apiKey: string | null;
  keySource: KeySource;
  model: string;
  effort: string;
  httpPort: number;
  root: string | null;
  uv: string;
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

export const DEFAULT_MODEL = "claude-opus-5-5";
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
  keychain?: () => Promise<string | null>;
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

function guessRoot(bundleDir: string | undefined): string | null {
  if (!bundleDir) return null;
  // Repo layout: <root>/m4l/ClaudePanel/dist/agent.js
  const candidate = resolve(bundleDir, "..", "..", "..");
  return existsSync(join(candidate, "mcp_server", "pyproject.toml")) ? candidate : null;
}

/** Key order: process env -> Keychain -> ~/.config/ableton-cc/env (docs/design/phase-5.md 4.7). */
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

  let apiKey: string | null = null;
  let keySource: KeySource = "missing";
  if (env.ANTHROPIC_API_KEY) {
    apiKey = env.ANTHROPIC_API_KEY;
    keySource = "env";
  } else {
    const kc = await (opts.keychain ?? (() => readKeychain()))();
    if (kc) {
      apiKey = kc;
      keySource = "keychain";
    } else if (file.ANTHROPIC_API_KEY) {
      apiKey = file.ANTHROPIC_API_KEY;
      keySource = "file";
    }
  }

  const effort = (get("ABLETON_CC_EFFORT") ?? DEFAULT_EFFORT).toLowerCase();
  const cfg = {
    keySource,
    model: get("ABLETON_CC_MODEL") ?? DEFAULT_MODEL,
    effort: EFFORTS.includes(effort) ? effort : DEFAULT_EFFORT,
    httpPort: intOr(get("ABLETON_CC_HTTP_PORT"), 8765),
    root: get("ABLETON_CC_ROOT") ?? guessRoot(opts.bundleDir),
    uv: get("ABLETON_CC_UV") ?? findUv(home),
    maxIter: intOr(get("ABLETON_CC_MAX_ITER"), 0),
    compactAt: Math.max(MIN_COMPACT_AT, intOr(get("ABLETON_CC_COMPACT_AT"), DEFAULT_COMPACT_AT)),
    fallbacks: !["0", "false", "no", "off"].includes((get("ABLETON_CC_FALLBACKS") ?? "1").toLowerCase()),
    spawn: !["0", "false", "no", "off"].includes((get("ABLETON_CC_SPAWN") ?? "1").toLowerCase()),
    confDir,
    tokenPath: join(confDir, "token"),
    logDir: opts.logDir ?? join(home, "Library", "Logs", "ableton-cc"),
  } as Config;
  Object.defineProperty(cfg, "apiKey", { value: apiKey, enumerable: false, writable: false });
  return cfg;
}

/** One-line, key-free description for logs and the Max console. */
export function describeConfig(cfg: Config): string {
  return `model ${cfg.model} effort ${cfg.effort} key ${cfg.keySource} port ${cfg.httpPort} fallbacks ${cfg.fallbacks ? "on" : "off"} maxIter ${cfg.maxIter || "none"} compactAt ${cfg.compactAt}`;
}
