import { execFile, spawn } from "node:child_process";
import { closeSync, openSync, readSync } from "node:fs";

/** One generic-password item. `keychain` is a keychain file; without it the user's default search list is used. */
export interface KeychainTarget {
  service: string;
  account: string;
  keychain?: string;
}

export interface KeychainLike {
  /** null when there is no item or the read failed. */
  read(): Promise<string | null>;
  /** Rejects on failure. The error text never holds the value or what `security` printed. */
  write(value: string): Promise<void>;
  /** true when one item was deleted. */
  remove(): Promise<boolean>;
}

export const KEY_RE = /^[A-Za-z0-9_-]{20,256}$/;
export const NAME_RE = /^[A-Za-z0-9._-]{1,64}$/; // service, account
export const PATH_RE = /^\/[A-Za-z0-9._\/-]{1,512}$/; // keychain file path
export const DEFAULT_SERVICE = "ableton-cc";

const SECURITY = "/usr/bin/security";

/** The two ABLETON_CC_KEYCHAIN_* variables are for development and are read from the process environment only. */
export function keychainTarget(env: NodeJS.ProcessEnv, username: string): KeychainTarget {
  const service = env.ABLETON_CC_KEYCHAIN_SERVICE ?? DEFAULT_SERVICE;
  if (!NAME_RE.test(service)) throw new Error("ABLETON_CC_KEYCHAIN_SERVICE is not a valid service name");
  const target: KeychainTarget = { service, account: NAME_RE.test(username) ? username : DEFAULT_SERVICE };
  const keychain = env.ABLETON_CC_KEYCHAIN_PATH;
  if (keychain !== undefined) {
    if (!PATH_RE.test(keychain)) throw new Error("ABLETON_CC_KEYCHAIN_PATH is not a valid absolute path");
    target.keychain = keychain;
  }
  return target;
}

/** The user's real item (the one the terminal command makes). */
export function isDefaultTarget(t: KeychainTarget): boolean {
  return t.service === DEFAULT_SERVICE && !t.keychain;
}

/**
 * The command line for `security -i`. Nothing is quoted: `-i` runs one command per line and splits it
 * on spaces, so every part must match its pattern or a value could smuggle in another command.
 */
export function addLine(t: KeychainTarget, value: string): string {
  if (!NAME_RE.test(t.service)) throw new Error("invalid keychain service");
  if (!NAME_RE.test(t.account)) throw new Error("invalid keychain account");
  if (!KEY_RE.test(value)) throw new Error("invalid key format");
  if (t.keychain !== undefined && !PATH_RE.test(t.keychain)) throw new Error("invalid keychain path");
  return `add-generic-password -U -s ${t.service} -a ${t.account} -w ${value}${t.keychain ? ` ${t.keychain}` : ""}`;
}

/** Keychain files start with "kych". */
function isKeychainFile(path: string): boolean {
  try {
    const fd = openSync(path, "r");
    try {
      const head = Buffer.alloc(4);
      return readSync(fd, head, 0, 4, 0) === 4 && head.toString("latin1") === "kych";
    } finally {
      closeSync(fd);
    }
  } catch {
    return false;
  }
}

export interface SecurityKeychainOptions {
  timeoutMs?: number;
  spawn?: typeof spawn;
  execFile?: typeof execFile;
}

export class SecurityKeychain implements KeychainLike {
  private readonly timeoutMs: number;
  private readonly spawnFn: typeof spawn;
  private readonly execFileFn: typeof execFile;

  constructor(
    private readonly target: KeychainTarget,
    opts: SecurityKeychainOptions = {},
  ) {
    this.timeoutMs = opts.timeoutMs ?? 5000;
    this.spawnFn = opts.spawn ?? spawn;
    this.execFileFn = opts.execFile ?? execFile;
  }

  /** Under `node --test` the user's real item is out of reach. */
  private blocked(): boolean {
    return !!process.env.NODE_TEST_CONTEXT && isDefaultTarget(this.target);
  }

  private keychainArg(): string[] {
    return this.target.keychain ? [this.target.keychain] : [];
  }

  /** Looks the item up by service only, so an item made in the terminal is found whatever its account is. */
  read(): Promise<string | null> {
    if (this.blocked()) return Promise.resolve(null);
    return new Promise((resolve) => {
      this.execFileFn(
        SECURITY,
        ["find-generic-password", "-s", this.target.service, "-w", ...this.keychainArg()],
        { timeout: this.timeoutMs, encoding: "utf8" },
        (err, stdout) => {
          if (err) return resolve(null);
          resolve(String(stdout).trim() || null);
        },
      );
    });
  }

  /** The value goes through stdin, never through the process arguments. */
  async write(value: string): Promise<void> {
    if (this.blocked()) throw new Error("the default keychain item is off limits in tests");
    const line = addLine(this.target, value);
    // `add-generic-password` with a path that does not exist exits 0 and writes to the login keychain instead
    // (docs/api-findings.md), so a wrong ABLETON_CC_KEYCHAIN_PATH would replace the user's real key.
    if (this.target.keychain && !isKeychainFile(this.target.keychain)) throw new Error("keychain file not found");
    await new Promise<void>((resolve, reject) => {
      // stdout and stderr are dropped: `security` may print the line it was given.
      const child = this.spawnFn(SECURITY, ["-i"], { stdio: ["pipe", "ignore", "ignore"] });
      const timer = setTimeout(() => {
        reject(new Error("security timed out"));
        child.kill("SIGKILL");
      }, this.timeoutMs);
      child.once("error", () => {
        clearTimeout(timer);
        reject(new Error("security could not be started"));
      });
      child.once("close", (code) => {
        clearTimeout(timer);
        if (code === 0) resolve();
        else reject(new Error(`security exit ${code}`));
      });
      child.stdin!.on("error", () => {}); // EPIPE when it exits early; the exit code tells
      child.stdin!.end(line + "\n");
    });
  }

  async remove(): Promise<boolean> {
    if (this.blocked()) throw new Error("the default keychain item is off limits in tests");
    return new Promise((resolve) => {
      this.execFileFn(SECURITY, ["delete-generic-password", "-s", this.target.service, ...this.keychainArg()], { timeout: this.timeoutMs }, (err) =>
        resolve(!err),
      );
    });
  }
}
