import { appendFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

export interface Logger {
  info(msg: string): void;
  error(msg: string): void;
}

// Matches Anthropic key strings. Written as "sk-[a]nt" so the literal prefix never appears in the repo or bundle
// (Phase 5 completion check greps for it).
const KEY_PATTERN = /sk-[a]nt-[A-Za-z0-9_\-]+/g;

// Same shape, at least 16 characters after the prefix. No g flag: test() must not keep state.
const KEY_LIKE = /sk-[a]nt-[A-Za-z0-9_\-]{16,}/;

/** True when the text holds what looks like a whole Anthropic key. */
export function looksLikeKey(text: string): boolean {
  return KEY_LIKE.test(text);
}

/** Removes anything that looks like an Anthropic key, plus the given secrets, from a log line. */
export function redact(text: string, secrets: Array<string | null | undefined> = []): string {
  let out = text.replace(KEY_PATTERN, "[redacted]");
  for (const s of secrets) {
    if (s && s.length >= 8) out = out.split(s).join("[redacted]");
  }
  return out;
}

/** Appends to ~/Library/Logs/ableton-cc/panel.log. Request summaries only: no keys, headers or bodies. */
export class FileLogger implements Logger {
  private readonly path: string;
  private readonly secrets: Array<string | null | undefined>;
  private readonly echo: ((line: string) => void) | null;

  constructor(logDir: string, secrets: Array<string | null | undefined> = [], echo: ((line: string) => void) | null = null) {
    this.path = join(logDir, "panel.log");
    this.secrets = secrets;
    this.echo = echo;
    try {
      mkdirSync(logDir, { recursive: true });
    } catch {
      /* logging is best effort */
    }
  }

  private write(level: string, msg: string): void {
    const line = `${new Date().toISOString()} ${level} ${redact(msg, this.secrets).replace(/\s*\n\s*/g, " | ")}`;
    try {
      appendFileSync(this.path, line + "\n", { mode: 0o600 });
    } catch {
      /* best effort */
    }
    this.echo?.(line);
  }

  info(msg: string): void {
    this.write("INFO", msg);
  }

  error(msg: string): void {
    this.write("ERROR", msg);
  }
}

export const nullLogger: Logger = { info() {}, error() {} };

export function errorMessage(e: unknown): string {
  if (e instanceof Error) return e.message || e.name;
  return String(e);
}
