import { readFileSync } from "node:fs";
import { join } from "node:path";
import { parseEnvFile } from "./config";
import { KEY_RE, type KeychainLike } from "./keychain";

// The API key while the agent runs (docs/design/phase-5.md 10.4, 10.5).

export type KeySource = "env" | "keychain" | "file" | "missing";
export type KeyError = "invalid_format" | "write_disabled" | "busy" | "keychain_failed" | "keychain_mismatch";

export interface KeyOpResult {
  ok: boolean;
  error?: KeyError;
  keySource: KeySource;
  keyStored: boolean;
}

export interface KeyStoreOptions {
  env: NodeJS.ProcessEnv;
  confDir: string;
  keychain: KeychainLike;
  /** false: save and clear are refused. */
  writable: boolean;
}

const MAX_SECRETS = 64;
/** Items with the same service but different accounts are deleted one by one. */
const MAX_REMOVE = 5;

/**
 * Holds the key in use. Everything that can hold a key is a # field, so JSON.stringify, Object.keys
 * and util.inspect show none of it.
 */
export class KeyStore {
  readonly #env: NodeJS.ProcessEnv;
  readonly #confDir: string;
  readonly #keychain: KeychainLike;
  readonly #writable: boolean;
  /** Always the same array: FileLogger keeps the reference, so keys added later are redacted too. */
  readonly #secrets: string[] = [];
  #apiKey: string | null = null;
  #source: KeySource = "missing";
  #stored = false;
  #tail: Promise<unknown> = Promise.resolve();

  constructor(opts: KeyStoreOptions) {
    this.#env = opts.env;
    this.#confDir = opts.confDir;
    this.#keychain = opts.keychain;
    this.#writable = opts.writable;
  }

  /** The key in use. */
  get apiKey(): string | null {
    return this.#apiKey;
  }

  get source(): KeySource {
    return this.#source;
  }

  /** The Keychain holds a key, in use or not. */
  get stored(): boolean {
    return this.#stored;
  }

  get writable(): boolean {
    return this.#writable;
  }

  /** What to redact: every key seen so far, replaced and mistyped ones included. */
  get secrets(): string[] {
    return this.#secrets;
  }

  /** Reads the three sources again: process env -> Keychain -> env file. */
  reload(): Promise<void> {
    return this.#serial(() => this.#load());
  }

  /** Stores the key in the Keychain. Success is judged by reading it back, not by the exit code. */
  save(raw: string): Promise<KeyOpResult> {
    return this.#serial(async () => {
      const key = raw.trim();
      if (key.length >= 8) this.#remember(key);
      const error = await this.#store(key);
      await this.#load();
      return this.#result(error);
    });
  }

  /** Deletes the stored key only. The environment variable and the env file stay as they are. */
  clear(): Promise<KeyOpResult> {
    return this.#serial(async () => {
      if (!this.#writable) return this.#result("write_disabled");
      try {
        for (let i = 0; i < MAX_REMOVE; i++) {
          await this.#keychain.remove();
          if ((await this.#keychain.read()) === null) break;
        }
      } catch {
        /* #load() below tells whether a key is left */
      }
      await this.#load();
      return this.#result(this.#stored ? "keychain_failed" : undefined);
    });
  }

  async #store(key: string): Promise<KeyError | undefined> {
    if (!KEY_RE.test(key)) return "invalid_format";
    if (!this.#writable) return "write_disabled";
    try {
      await this.#keychain.write(key);
    } catch {
      return "keychain_failed";
    }
    const back = await this.#keychain.read();
    if (back === null) return "keychain_failed";
    return back === key ? undefined : "keychain_mismatch";
  }

  async #load(): Promise<void> {
    const env = this.#env.ANTHROPIC_API_KEY || null;
    const keychain = await this.#keychain.read();
    let file: string | null = null;
    try {
      file = parseEnvFile(readFileSync(join(this.#confDir, "env"), "utf8")).ANTHROPIC_API_KEY || null;
    } catch {
      /* no env file */
    }
    this.#stored = keychain !== null;
    this.#apiKey = env ?? keychain ?? file;
    this.#source = env ? "env" : keychain ? "keychain" : file ? "file" : "missing";
    // Shadowed keys are redacted too.
    for (const k of [env, keychain, file]) if (k) this.#remember(k);
  }

  #remember(secret: string): void {
    if (this.#secrets.includes(secret)) return;
    this.#secrets.push(secret);
    while (this.#secrets.length > MAX_SECRETS) {
      const oldest = this.#secrets.findIndex((s) => s !== this.#apiKey);
      this.#secrets.splice(oldest, 1);
    }
  }

  #result(error?: KeyError): KeyOpResult {
    const r: KeyOpResult = { ok: !error, keySource: this.#source, keyStored: this.#stored };
    if (error) r.error = error;
    return r;
  }

  /** One operation at a time, in call order. A failed one does not stop the next. */
  #serial<T>(fn: () => Promise<T>): Promise<T> {
    const p = this.#tail.then(fn);
    this.#tail = p.catch(() => undefined);
    return p;
  }
}

export interface KeyResultEvent extends KeyOpResult {
  type: "key_result";
  id: string;
  op: "set" | "clear";
  message: string;
}

/** Fixed texts: the input and the output of `security` never get in here. */
export const KEY_MESSAGES: Record<KeyError, string> = {
  invalid_format: "키 형식이 아닙니다. 키만 넣었는지 확인하세요(영문, 숫자, _, -).",
  write_disabled: "개발 실행에서는 키를 저장하지 않습니다. ABLETON_CC_KEYCHAIN_PATH를 주고 다시 실행하세요.",
  busy: "작업이 끝난 뒤에 지우세요.",
  keychain_failed: "Keychain에 쓰지 못했습니다. 터미널 명령이나 env 파일로 키를 넣으세요.",
  keychain_mismatch:
    "새 키가 Keychain에서 읽히지 않습니다. 쓰는 키는 바뀌지 않았습니다. Keychain 접근 앱에서 ableton-cc 항목이 둘 이상인지 확인하세요.",
};
export const KEY_SAVED = "저장했습니다. 다음 메시지부터 이 키를 씁니다.";
export const KEY_SAVED_SHADOWED = "저장했습니다. 지금은 환경 변수 ANTHROPIC_API_KEY의 키를 씁니다.";
export const KEY_CLEARED = "저장한 키를 지웠습니다.";

/** Runs one key_set / key_clear message. The answer goes only to the asking socket and never holds the key. */
export async function handleKeyMessage(
  keys: KeyStore,
  msg: { type: "key_set"; id: string; key: string } | { type: "key_clear"; id: string },
  ctx: { busy: boolean },
): Promise<KeyResultEvent> {
  const op = msg.type === "key_set" ? "set" : "clear";
  let r: KeyOpResult;
  if (msg.type === "key_set") r = await keys.save(msg.key);
  else if (ctx.busy) r = { ok: false, error: "busy", keySource: keys.source, keyStored: keys.stored };
  else r = await keys.clear();
  const message = r.error ? KEY_MESSAGES[r.error] : op === "clear" ? KEY_CLEARED : r.keySource === "env" ? KEY_SAVED_SHADOWED : KEY_SAVED;
  return { type: "key_result", id: msg.id, op, ...r, message };
}
