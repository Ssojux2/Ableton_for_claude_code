import { addTokens, compactionTokens, toTokens, tokensCost, zeroTokens, type Tokens, type UsageLike } from "./cost";
import { errorMessage, looksLikeKey, nullLogger, type Logger } from "./log";
import { classify, POLICY, type Policy, type ToolKind } from "./policy";
import { buildSystem } from "./prompt";
import { readSkill } from "./skills";
import { LOCAL_TOOLS, toClaudeTools, type ClaudeTool, type ToolInfo } from "./tools";

// ---------------------------------------------------------------------------------------------
// Minimal shapes of the Anthropic SDK surface the agent uses. Field names follow the claude-api
// skill (typescript/claude-api/streaming.md, tool-use.md; shared/model-migration.md): stream()
// returns a MessageStream with on("text"), finalMessage() and abort(); stop_reason values
// end_turn | max_tokens | stop_sequence | tool_use | pause_turn | refusal.
// ---------------------------------------------------------------------------------------------

export type ContentBlock = { type: string; [k: string]: unknown };

export interface MessageParam {
  role: "user" | "assistant";
  content: ContentBlock[];
}

export interface MessageLike {
  id?: string;
  model?: string;
  content: ContentBlock[];
  stop_reason: string | null;
  usage?: UsageLike;
}

export interface StreamEventLike {
  type: string;
  content_block?: { type: string };
}

export interface StreamLike {
  on(event: "text", fn: (delta: string) => void): unknown;
  on(event: "streamEvent", fn: (event: StreamEventLike) => void): unknown;
  finalMessage(): Promise<MessageLike>;
  abort(): void;
}

export interface RequestParams {
  model: string;
  max_tokens: number;
  system: Array<{ type: "text"; text: string; cache_control: { type: "ephemeral" } }>;
  tools: ClaudeTool[];
  tool_choice: { type: "auto" };
  output_config: { effort: string };
  cache_control: { type: "ephemeral" };
  context_management?: { edits: Array<{ type: "compact_20260112"; trigger: { type: "input_tokens"; value: number } }> };
  fallbacks?: "default";
  messages: MessageParam[];
}

export interface RequestOptions {
  headers?: Record<string, string>;
  signal?: AbortSignal;
}

export interface AnthropicLike {
  messages: { stream(params: RequestParams, options: RequestOptions): StreamLike };
}

export interface ToolCallResult {
  text: string;
  isError: boolean;
}

export interface McpLike {
  callTool(name: string, args: Record<string, unknown>, timeoutMs?: number, signal?: AbortSignal): Promise<ToolCallResult>;
}

// ---------------------------------------------------------------------------------------------
// WebSocket events agent -> UI (docs/design/phase-5.md 4.6). `state` and `history` are produced
// by main.ts; the agent emits the rest.
// ---------------------------------------------------------------------------------------------

/** What the history replay keeps of an attached image: no image data, at most a small thumbnail. */
export interface HistoryImage {
  media_type: string;
  /** Base64 length of the image that was sent. */
  bytes: number;
  thumb?: string;
}

export type HistoryItem =
  | { kind: "user"; text: string; images?: HistoryImage[] }
  | { kind: "assistant"; text: string }
  | { kind: "tool"; id: string; name: string; args: unknown; toolKind: ToolKind; status: "running" | "ok" | "error"; summary?: string }
  | { kind: "confirm"; id: string; name: string; args: unknown; pending: boolean }
  | { kind: "notice"; text: string }
  | { kind: "error"; message: string };

export interface UsageEvent {
  type: "usage";
  turn: Tokens;
  session: Tokens;
  costTurn: number | null;
  costSession: number | null;
}

/** A message typed while a turn was running, waiting for its own turn. */
export interface QueueItemView {
  id: string;
  text: string;
  images?: HistoryImage[];
}

/** Queue state. `restored` returns dropped messages (with image data) to the input box. */
export interface QueueEvent {
  type: "queue";
  items: QueueItemView[];
  restored?: Array<{ text: string; images?: ImageInput[] }>;
}

export type AgentEvent =
  | { type: "user_message"; text: string; images?: HistoryImage[] }
  | { type: "assistant_delta"; text: string }
  | { type: "assistant_done" }
  | { type: "tool_call"; id: string; name: string; args: unknown; kind: ToolKind }
  | { type: "tool_result"; id: string; ok: boolean; summary: string }
  | { type: "confirm_request"; id: string; name: string; args: unknown }
  | UsageEvent
  | QueueEvent
  | { type: "notice"; text: string }
  | { type: "error"; message: string };

export interface UiEvents {
  emit(event: AgentEvent): void;
}

export interface AgentConfig {
  model: string;
  effort: string;
  /** Tool-loop cap per turn; 0 = none. */
  maxIter: number;
  /** Input tokens at which the API compacts the conversation (default COMPACT_AT). */
  compactAt?: number;
  fallbacks: boolean;
}

export interface AgentTimeouts {
  requestMs: number;
  toolMs: number;
  snapshotMs: number;
  confirmMs: number;
}

export const DEFAULT_TIMEOUTS: AgentTimeouts = { requestMs: 600_000, toolMs: 60_000, snapshotMs: 15_000, confirmMs: 120_000 };

export interface AgentHooks {
  onBusy?(busy: boolean): void;
  onBridge?(ok: boolean): void;
  onNotice?(text: string): void;
  /** The API refused the key (401). */
  onAuthError?(): void;
}

export interface AgentDeps {
  client: AnthropicLike;
  mcp: McpLike;
  ui: UiEvents;
  cfg: AgentConfig;
  /** MCP tools/list result (with annotations). Fixed for the life of the agent (prompt cache, thinking binding). */
  tools: ToolInfo[];
  /** MCP initialize instructions. */
  instructions?: string;
  policy?: Policy;
  log?: Logger;
  hooks?: AgentHooks;
  timeouts?: Partial<AgentTimeouts>;
  now?: () => number;
}

export const FALLBACK_BETA = "server-side-fallback-2026-07-01";
export const COMPACT_BETA = "compact-2026-01-12";
export const COMPACT_AT = 150_000;
/** Streaming request, so the output cap can be generous (claude-api skill: ~64000 for streaming). */
export const MAX_TOKENS = 64000;
export const SNAPSHOT_LIMIT = 4000;
export const RESULT_LIMIT = 30000;
export const SUMMARY_LIMIT = 300;
/** Automatic resumes after a cut-off response, per turn (as Claude Code does). */
export const MAX_OUTPUT_RECOVERY = 3;
export const RESUME_PROMPT =
  "Output token limit hit. Resume directly from where you stopped - no apology, no recap of what you were doing. " +
  "Pick up mid-thought if that is where the cut happened. Break the remaining work into smaller pieces.";
export const COMPACT_NOTICE = "대화가 길어져 앞부분을 요약했습니다(컨텍스트 압축). 이어서 진행합니다.";
export const CUT_OFF = "Not run: the response was cut off before this call was complete.";

export const MAX_IMAGES = 5;
export const MAX_IMAGE_B64 = Math.floor(3.5 * 1024 * 1024);
export const MAX_THUMB = 48 * 1024;
export const IMAGE_TYPES = ["image/png", "image/jpeg", "image/gif", "image/webp"] as const;
export type ImageMediaType = (typeof IMAGE_TYPES)[number];

/** An image from the UI (`{type:"user", text, images}`). */
export interface ImageInput {
  media_type: string;
  data: string;
  thumb?: string;
}

export interface ImageBlock {
  type: "image";
  source: { type: "base64"; media_type: ImageMediaType; data: string };
  [k: string]: unknown;
}

const BASE64 = /^[A-Za-z0-9+/]+={0,2}$/;
const THUMB = /^data:image\/(png|jpeg|webp|gif);base64,[A-Za-z0-9+/]+={0,2}$/;

/**
 * Checks media type, count and size of attached images. On success returns the API image blocks
 * (claude-api skill, typescript/claude-api/README.md -> Vision, Base64) and what history keeps.
 */
export function validateImages(
  images: ImageInput[] | undefined,
): { ok: true; blocks: ImageBlock[]; history: HistoryImage[] } | { ok: false; message: string } {
  const list = images ?? [];
  if (list.length > MAX_IMAGES) return { ok: false, message: `이미지는 한 메시지에 ${MAX_IMAGES}장까지 보낼 수 있습니다(${list.length}장 첨부됨).` };
  const blocks: ImageBlock[] = [];
  const history: HistoryImage[] = [];
  for (let i = 0; i < list.length; i++) {
    const img = list[i];
    const n = i + 1;
    if (!(IMAGE_TYPES as readonly string[]).includes(img.media_type)) {
      return { ok: false, message: `이미지 ${n}: 형식 ${img.media_type || "(없음)"}은 보낼 수 없습니다. PNG, JPEG, GIF, WebP만 됩니다.` };
    }
    if (!img.data) return { ok: false, message: `이미지 ${n}: 데이터가 비어 있습니다.` };
    if (img.data.length > MAX_IMAGE_B64) {
      return { ok: false, message: `이미지 ${n}: ${(img.data.length / 1048576).toFixed(1)} MB로 한도 3.5 MB를 넘습니다. 더 작게 줄여 주세요.` };
    }
    if (img.data.length % 4 !== 0 || !BASE64.test(img.data)) return { ok: false, message: `이미지 ${n}: base64 데이터가 올바르지 않습니다.` };
    blocks.push({ type: "image", source: { type: "base64", media_type: img.media_type as ImageMediaType, data: img.data } });
    const h: HistoryImage = { media_type: img.media_type, bytes: img.data.length };
    if (typeof img.thumb === "string" && img.thumb.length <= MAX_THUMB && THUMB.test(img.thumb)) h.thumb = img.thumb;
    history.push(h);
  }
  return { ok: true, blocks, history };
}

/** Input sent while busy: "queue" waits for the running turn, "now" interrupts it and runs next. */
export type SubmitMode = "queue" | "now";

interface QueuedItem {
  id: string;
  text: string;
  images?: ImageInput[];
  blocks: ImageBlock[];
  history: HistoryImage[];
}

export const DENIED = "User denied this call in the panel.";
export const ABORTED = "aborted by user";

type ToolResultBlock = { type: "tool_result"; tool_use_id: string; content: string; is_error?: true };
type ToolUseBlock = { type: "tool_use"; id: string; name: string; input: unknown };

function truncate(text: string, limit: number): string {
  return text.length > limit ? text.slice(0, limit) + `\n...[truncated ${text.length - limit} chars]` : text;
}

function oneLine(text: string, limit: number): string {
  const t = text.replace(/\s+/g, " ").trim();
  return t.length > limit ? t.slice(0, limit - 1) + "…" : t;
}

/** Rejects after `ms` or when `signal` aborts; the timer never outlives the call. */
function withTimeout<T>(p: Promise<T>, ms: number, what: string, signal?: AbortSignal): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let onAbort: (() => void) | undefined;
  const t = new Promise<never>((_, reject) => {
    timer = setTimeout(() => reject(new Error(`${what} timed out after ${Math.round(ms / 1000)} s`)), ms);
    if (signal) {
      onAbort = () => reject(new Error(ABORTED));
      if (signal.aborted) onAbort();
      else signal.addEventListener("abort", onAbort, { once: true });
    }
  });
  return Promise.race([p, t]).finally(() => {
    clearTimeout(timer);
    if (signal && onAbort) signal.removeEventListener("abort", onAbort);
  });
}

/** AbortSignal.any is Node 20+; node.script may be Node 18. */
function anySignal(signals: AbortSignal[]): { signal: AbortSignal; dispose(): void } {
  const ac = new AbortController();
  const listeners: Array<[AbortSignal, () => void]> = [];
  for (const s of signals) {
    if (s.aborted) {
      ac.abort(s.reason);
      break;
    }
    const fn = () => ac.abort(s.reason);
    s.addEventListener("abort", fn, { once: true });
    listeners.push([s, fn]);
  }
  return {
    signal: ac.signal,
    dispose() {
      for (const [s, fn] of listeners) s.removeEventListener("abort", fn);
    },
  };
}

/**
 * Blocks before the last `fallback` block that go back: the API uses the place of a `fallback` to check the
 * thinking around it, and a `compaction` block stands for the turns before it.
 */
const ECHO_BEFORE_FALLBACK = new Set(["text", "fallback", "compaction"]);

/**
 * After a server-side fallback that happened mid-output, thinking and tool_use before the last `fallback`
 * block must not be echoed back (docs refusals-and-fallback/server-side-fallback/responses -> "Send the turn
 * back"). Everything else is passed back unchanged (same reference).
 */
export function echoContent(content: ContentBlock[]): ContentBlock[] {
  let last = -1;
  content.forEach((b, i) => {
    if (b.type === "fallback") last = i;
  });
  if (last <= 0) return content;
  return content.filter((b, i) => i >= last || ECHO_BEFORE_FALLBACK.has(b.type));
}

/** The API refused the request itself (invalid or too large): sending the same history again fails again. */
function isRejectedRequest(e: unknown): boolean {
  const status = (e as { status?: unknown })?.status;
  return status === 400 || status === 413;
}

function isAuthError(e: unknown): boolean {
  return (e as { status?: unknown })?.status === 401;
}

export const AUTH_ERROR = "API 키가 거부되었습니다(401). 채팅 창의 API 키 버튼에서 키를 다시 넣은 뒤 메시지를 다시 보내세요.";
export const RETENTION_ERROR =
  "이 모델은 30일 데이터 보존이 필요합니다(400). Claude Console에서 조직이나 워크스페이스의 데이터 보존 설정을 확인하세요. " +
  "보존을 켤 수 없으면 ~/.config/ableton-cc/env에 ABLETON_CC_MODEL=claude-opus-5-5를 적고 장치를 다시 올리면 이전 모델을 씁니다.";
export const KEY_IN_MESSAGE = "메시지에 API 키로 보이는 글이 있어 보내지 않았습니다. 키는 채팅 창의 API 키 버튼에서 넣습니다.";

/** Opus 5.6 and later refuse every request of an organization without 30-day data retention. */
function isRetentionError(e: unknown): boolean {
  return (e as { status?: unknown })?.status === 400 && /data[ _-]?retention/i.test(errorMessage(e));
}

function apiErrorMessage(e: unknown): string {
  const status = (e as { status?: unknown })?.status;
  const msg = errorMessage(e);
  if (isAuthError(e)) return AUTH_ERROR;
  if (isRetentionError(e)) return RETENTION_ERROR;
  if (status === 429) return "요청 한도에 걸렸습니다(429). 잠시 뒤 다시 보내세요.";
  if (status === 529) return "API가 과부하 상태입니다(529). 잠시 뒤 다시 보내세요.";
  if (typeof status === "number") return `API 오류 ${status}: ${msg}`;
  return `오류: ${msg}`;
}

export class Agent {
  readonly system: string;
  private claudeTools: ClaudeTool[];
  private readonly toolIndex: Map<string, ToolInfo>;
  private readonly dropped = new Set<string>();
  /** Set when the API rejected the compaction parameter; later requests go without it. */
  private compactOff = false;
  private readonly policy: Policy;
  private readonly log: Logger;
  private readonly hooks: AgentHooks;
  private readonly timeouts: AgentTimeouts;

  /** Conversation history: append-only (except a user message the API rejected or a 401, see runOne), assistant content passed back unchanged. */
  readonly messages: MessageParam[] = [];
  private transcript: HistoryItem[] = [];
  private openAssistant: { kind: "assistant"; text: string } | null = null;

  private busy = false;
  private ac: AbortController | null = null;
  private resetPending = false;
  private interrupting = false;
  private queue: QueuedItem[] = [];
  private queueSeq = 0;
  private readonly pending = new Map<string, (ok: boolean) => void>();
  confirmAllWrites = false;

  private sessionTokens: Tokens = zeroTokens();
  private sessionCost: number | null = 0;

  constructor(private readonly deps: AgentDeps) {
    this.policy = deps.policy ?? POLICY;
    this.log = deps.log ?? nullLogger;
    this.hooks = deps.hooks ?? {};
    this.timeouts = { ...DEFAULT_TIMEOUTS, ...(deps.timeouts ?? {}) };
    this.system = buildSystem(deps.instructions);
    this.toolIndex = new Map([...deps.tools, ...LOCAL_TOOLS].map((t) => [t.name, t]));
    this.claudeTools = toClaudeTools(deps.tools, LOCAL_TOOLS);
  }

  get isBusy(): boolean {
    return this.busy;
  }

  get toolCount(): number {
    return this.claudeTools.length;
  }

  get droppedTools(): string[] {
    return [...this.dropped];
  }

  history(): HistoryItem[] {
    return this.transcript.map((i) => ({ ...i }));
  }

  usageEvent(turn: Tokens = zeroTokens(), costTurn: number | null = 0): UsageEvent {
    return { type: "usage", turn, session: { ...this.sessionTokens }, costTurn, costSession: this.sessionCost };
  }

  private emit(ev: AgentEvent): void {
    switch (ev.type) {
      case "user_message":
        this.transcript.push(ev.images?.length ? { kind: "user", text: ev.text, images: ev.images } : { kind: "user", text: ev.text });
        break;
      case "assistant_delta":
        if (!this.openAssistant) {
          this.openAssistant = { kind: "assistant", text: "" };
          this.transcript.push(this.openAssistant);
        }
        this.openAssistant.text += ev.text;
        break;
      case "assistant_done":
        this.openAssistant = null;
        break;
      case "tool_call":
        this.transcript.push({ kind: "tool", id: ev.id, name: ev.name, args: ev.args, toolKind: ev.kind, status: "running" });
        break;
      case "confirm_request":
        this.transcript.push({ kind: "confirm", id: ev.id, name: ev.name, args: ev.args, pending: true });
        break;
      case "tool_result":
        for (const item of this.transcript) {
          if (item.kind === "tool" && item.id === ev.id) {
            item.status = ev.ok ? "ok" : "error";
            item.summary = ev.summary;
          } else if (item.kind === "confirm" && item.id === ev.id) {
            item.pending = false;
          }
        }
        break;
      case "notice":
        this.transcript.push({ kind: "notice", text: ev.text });
        break;
      case "error":
        this.transcript.push({ kind: "error", message: ev.message });
        break;
    }
    try {
      this.deps.ui.emit(ev);
    } catch (e) {
      this.log.error(`ui emit failed: ${errorMessage(e)}`);
    }
  }

  private setBusy(b: boolean): void {
    this.busy = b;
    this.hooks.onBusy?.(b);
  }

  // -------------------------------------------------------------------------------------------
  // Public API
  // -------------------------------------------------------------------------------------------

  async run(userText: string, images?: ImageInput[]): Promise<void> {
    const item = this.prepare(userText, images);
    if (!item) return;
    if (this.busy) {
      this.emit({ type: "error", message: "이전 요청을 처리하는 중입니다. 끝나거나 Stop을 누른 뒤 보내세요." });
      return;
    }
    await this.start(item);
  }

  /**
   * Panel input. Idle: runs now. Busy: "queue" waits until the running turn ends; "now" puts the
   * message first and interrupts the running turn (like Stop, but the queue keeps going).
   */
  async submit(userText: string, images?: ImageInput[], mode: SubmitMode = "queue"): Promise<void> {
    const item = this.prepare(userText, images);
    if (!item) return;
    if (!this.busy) return this.start(item);
    if (mode === "now") this.queue.unshift(item);
    else this.queue.push(item);
    this.log.info(`queued ${item.id} (${mode}): ${item.text.length} chars, ${item.blocks.length} images, queue ${this.queue.length}`);
    this.emitQueue();
    if (mode === "now") this.interrupt();
  }

  /** Runs a queued message now: moves it first and interrupts the running turn. */
  sendNow(id: string): void {
    const i = this.queue.findIndex((q) => q.id === id);
    if (i < 0) return;
    this.queue.unshift(...this.queue.splice(i, 1));
    this.emitQueue();
    this.interrupt();
  }

  cancelQueued(id: string): void {
    const i = this.queue.findIndex((q) => q.id === id);
    if (i < 0) return;
    this.queue.splice(i, 1);
    this.emitQueue();
  }

  queueEvent(): QueueEvent {
    return {
      type: "queue",
      items: this.queue.map((q) => (q.history.length ? { id: q.id, text: q.text, images: q.history } : { id: q.id, text: q.text })),
    };
  }

  /** Stop button: aborts the stream or the running tools; the history stays valid. Queued messages go back to the input. */
  abort(): void {
    this.dropQueue();
    if (this.ac && !this.ac.signal.aborted) {
      this.log.info("abort requested");
      this.ac.abort(new Error(ABORTED));
    }
  }

  /** New chat: clears history and session cost (memory only, nothing is saved). */
  reset(): void {
    if (this.busy) {
      this.resetPending = true;
      this.abort();
    } else {
      this.clear();
    }
  }

  confirm(id: string, ok: boolean): void {
    this.pending.get(String(id))?.(ok === true);
  }

  // -------------------------------------------------------------------------------------------

  private prepare(userText: string, images?: ImageInput[]): QueuedItem | null {
    const text = String(userText ?? "").trim();
    if (!text && !images?.length) return null;
    if (looksLikeKey(text)) {
      // No user_message event: the text reaches neither the history nor the API.
      this.log.info("user message rejected: looks like a key");
      this.emit({ type: "error", message: KEY_IN_MESSAGE });
      return null;
    }
    const checked = validateImages(images);
    if (!checked.ok) {
      this.log.info(`user images rejected: ${images?.length ?? 0} images`);
      this.emit({ type: "error", message: checked.message });
      return null;
    }
    return { id: `q${++this.queueSeq}`, text, images, blocks: checked.blocks, history: checked.history };
  }

  /** Runs `first`, then every queued message, as one busy period. */
  private async start(first: QueuedItem): Promise<void> {
    this.setBusy(true);
    try {
      let item: QueuedItem | undefined = first;
      while (item) {
        await this.runOne(item);
        if (this.resetPending) this.clear();
        item = this.queue.shift();
        if (item) this.emitQueue();
      }
    } finally {
      this.setBusy(false);
    }
  }

  private async runOne(item: QueuedItem): Promise<void> {
    const ac = new AbortController();
    this.ac = ac;
    this.interrupting = false;
    const turnStart = this.messages.length;
    try {
      await this.turn(item.text, ac, item.blocks, item.history);
    } catch (e) {
      if (!ac.signal.aborted) {
        this.log.error(`turn failed: ${errorMessage(e)}`);
        let message = apiErrorMessage(e);
        if (isAuthError(e)) {
          // Only the user message was added: drop it, so sending it again with a good key does not repeat it.
          if (this.messages.length === turnStart + 1) this.messages.length = turnStart;
          this.hooks.onAuthError?.();
        } else if (isRejectedRequest(e)) {
          if (this.messages.length === turnStart + 1) {
            // Only the user message was added: drop it, or every later request would carry it and fail too.
            this.messages.length = turnStart;
            message += " 이 메시지는 대화에서 뺐습니다.";
            if (!isRetentionError(e)) message += " 다음 메시지도 같은 오류가 나면 New chat으로 다시 시작하세요.";
          } else if (!isRetentionError(e)) {
            message += " 같은 오류가 계속 나면 New chat으로 다시 시작하세요.";
          }
        }
        this.emit({ type: "error", message });
      }
    } finally {
      if (this.openAssistant) this.emit({ type: "assistant_done" });
      this.ac = null;
    }
  }

  /** Aborts the running turn but keeps the queue, whose first message runs next. */
  private interrupt(): void {
    if (this.ac && !this.ac.signal.aborted) {
      this.log.info("interrupt for queued message");
      this.interrupting = true;
      this.ac.abort(new Error(ABORTED));
    }
  }

  private emitAborted(): void {
    this.emit({ type: "error", message: this.interrupting ? "중단하고 새 메시지를 보냅니다." : "사용자가 중단했습니다." });
  }

  private emitQueue(): void {
    this.emit(this.queueEvent());
  }

  /** Empties the queue and hands the messages back to the UI input box. */
  private dropQueue(): void {
    const items = this.queue;
    this.queue = [];
    if (!items.length) return;
    this.log.info(`queue dropped: ${items.length} messages returned to the input`);
    this.emit({ type: "queue", items: [], restored: items.map((q) => (q.images?.length ? { text: q.text, images: q.images } : { text: q.text })) });
  }

  private clear(): void {
    this.resetPending = false;
    this.queue = [];
    this.messages.length = 0;
    this.transcript = [];
    this.openAssistant = null;
    this.sessionTokens = zeroTokens();
    this.sessionCost = 0;
    this.log.info("history cleared");
  }

  private async snapshot(): Promise<string> {
    let snap: string;
    try {
      const r = await withTimeout(this.deps.mcp.callTool("get_session_overview", {}, this.timeouts.snapshotMs), this.timeouts.snapshotMs, "get_session_overview", this.ac?.signal);
      snap = r.isError ? `unavailable: ${r.text}` : r.text;
      this.hooks.onBridge?.(!r.isError);
    } catch (e) {
      snap = `unavailable: ${errorMessage(e)}`;
      this.hooks.onBridge?.(false);
    }
    return truncate(snap, SNAPSHOT_LIMIT);
  }

  private async turn(text: string, ac: AbortController, imageBlocks: ImageBlock[] = [], historyImages: HistoryImage[] = []): Promise<void> {
    this.emit(historyImages.length ? { type: "user_message", text, images: historyImages } : { type: "user_message", text });
    const snap = await this.snapshot();
    // Text-only turns keep exactly the old shape: [snapshot, text].
    const content: ContentBlock[] = [{ type: "text", text: `<session_snapshot>\n${snap}\n</session_snapshot>` }, ...imageBlocks];
    if (text) content.push({ type: "text", text });
    this.messages.push({ role: "user", content });
    const imgs = imageBlocks.length
      ? `, ${imageBlocks.length} images ${Math.round(imageBlocks.reduce((n, b) => n + b.source.data.length, 0) / 1024)} KiB b64`
      : "";
    this.log.info(`turn start: ${text.length} chars${imgs}, snapshot ${snap.length} chars, history ${this.messages.length} messages`);

    let turnTokens = zeroTokens();
    let turnCost: number | null = 0;
    let recoveries = 0;
    const maxIter = this.deps.cfg.maxIter > 0 ? this.deps.cfg.maxIter : Infinity;

    // Like Claude Code: the turn runs until the model ends it. Context is compacted server-side,
    // cut-off responses resume on their own, pause_turn continues; only Stop (or maxIter, if set) ends it early.
    for (let iter = 0; iter < maxIter; iter++) {
      const final = ac.signal.aborted ? null : await this.request(ac);
      if (!final) {
        this.emitAborted();
        return;
      }

      const t = toTokens(final.usage);
      const compacted = compactionTokens(final.usage);
      const billed = addTokens(t, compacted);
      turnTokens = addTokens(turnTokens, billed);
      this.sessionTokens = addTokens(this.sessionTokens, billed);
      const c = tokensCost(billed, final.model || this.deps.cfg.model);
      turnCost = turnCost === null || c === null ? null : turnCost + c;
      this.sessionCost = this.sessionCost === null || c === null ? null : this.sessionCost + c;
      this.emit({ type: "usage", turn: turnTokens, session: { ...this.sessionTokens }, costTurn: turnCost, costSession: this.sessionCost });

      const stop = final.stop_reason;
      this.log.info(
        `response ${final.id ?? "?"} model ${final.model ?? "?"} stop ${stop} in ${t.input} out ${t.output} cache_read ${t.cacheRead} cache_write ${t.cacheWrite}` +
          (compacted.input || compacted.output ? ` compaction in ${compacted.input + compacted.cacheRead + compacted.cacheWrite} out ${compacted.output}` : ""),
      );

      if (stop === "refusal") {
        // Declined (classifier or model). The partial output is discarded, not echoed.
        this.emit({ type: "assistant_done" });
        this.emit({ type: "error", message: "모델이 거부했습니다. 요청을 바꿔 보내거나 New chat으로 다시 시작하세요." });
        return;
      }

      // Full content, so a compaction block goes back too (the API drops what came before it).
      const content = echoContent(final.content);
      this.messages.push({ role: "assistant", content });
      this.emit({ type: "assistant_done" });

      // From the echoed content: a tool_use left out of the history must not run or get a tool_result.
      const toolUses = content.filter((b): b is ToolUseBlock & ContentBlock => b.type === "tool_use");

      if (stop === "max_tokens") {
        const closed = toolUses.map((b) => ({ type: "tool_result", tool_use_id: b.id, content: CUT_OFF, is_error: true }) as ContentBlock);
        if (++recoveries > MAX_OUTPUT_RECOVERY) {
          if (closed.length) this.messages.push({ role: "user", content: closed });
          this.emit({ type: "error", message: `응답이 출력 한도에 ${MAX_OUTPUT_RECOVERY}번 잘려 멈췄습니다. '계속'이라고 보내면 이어집니다.` });
          return;
        }
        // One user message: the dangling tool_use answers first, then the resume prompt.
        this.messages.push({ role: "user", content: [...closed, { type: "text", text: RESUME_PROMPT }] });
        this.emit({ type: "notice", text: `응답이 출력 한도에 걸려 이어서 진행합니다 (${recoveries}/${MAX_OUTPUT_RECOVERY}).` });
        continue;
      }
      if (stop === "model_context_window_exceeded") {
        this.closeToolUses(toolUses, CUT_OFF);
        this.emit({ type: "error", message: "컨텍스트가 가득 찼습니다. New chat으로 새 채팅을 시작하세요." });
        return;
      }
      if (stop === "pause_turn") continue;
      if (stop !== "tool_use" || toolUses.length === 0) return; // end_turn, stop_sequence, ...

      const results = await this.execTools(toolUses, ac.signal);
      this.messages.push({ role: "user", content: results });
      if (ac.signal.aborted) {
        this.emitAborted();
        return;
      }
    }
    this.emit({ type: "error", message: `도구 반복 한도(${maxIter}회, ABLETON_CC_MAX_ITER)에 도달해 멈췄습니다. '계속'이라고 보내면 이어집니다.` });
  }

  /** Answers every tool_use in the last assistant message so the next request is valid. */
  private closeToolUses(toolUses: ToolUseBlock[], why: string): void {
    if (!toolUses.length) return;
    this.messages.push({
      role: "user",
      content: toolUses.map((b) => ({ type: "tool_result", tool_use_id: b.id, content: why, is_error: true })),
    });
  }

  buildParams(): RequestParams {
    const cfg = this.deps.cfg;
    const params: RequestParams = {
      model: cfg.model,
      max_tokens: MAX_TOKENS,
      system: [{ type: "text", text: this.system, cache_control: { type: "ephemeral" } }],
      tools: this.claudeTools,
      tool_choice: { type: "auto" },
      output_config: { effort: cfg.effort },
      // Automatic breakpoint for the growing conversation tail (claude-api skill,
      // shared/prompt-caching.md -> "The robust combination for agent loops").
      cache_control: { type: "ephemeral" },
      // Server-side compaction (claude-api skill, Compaction; docs compaction-threshold): past the trigger the API
      // summarizes earlier turns into a `compaction` block at the start of the response.
      messages: [...this.messages],
    };
    if (!this.compactOff) {
      params.context_management = { edits: [{ type: "compact_20260112", trigger: { type: "input_tokens", value: cfg.compactAt ?? COMPACT_AT } }] };
    }
    if (cfg.fallbacks) params.fallbacks = "default";
    return params;
  }

  buildOptions(signal?: AbortSignal): RequestOptions {
    const betas = [...(this.compactOff ? [] : [COMPACT_BETA]), ...(this.deps.cfg.fallbacks ? [FALLBACK_BETA] : [])];
    const opts: RequestOptions = {};
    if (betas.length) opts.headers = { "anthropic-beta": betas.join(",") };
    if (signal) opts.signal = signal;
    return opts;
  }

  /** One streamed request. Returns null when aborted. Retries once without a tool whose schema was rejected. */
  private async request(ac: AbortController): Promise<MessageLike | null> {
    for (let attempt = 0; ; attempt++) {
      const params = this.buildParams();
      const timeout = new AbortController();
      const timer = setTimeout(() => timeout.abort(new Error("request timed out")), this.timeouts.requestMs);
      const combined = anySignal([ac.signal, timeout.signal]);
      let stream: StreamLike | null = null;
      const onAbort = () => {
        try {
          stream?.abort();
        } catch {
          /* ignore */
        }
      };
      combined.signal.addEventListener("abort", onAbort, { once: true });
      try {
        stream = this.deps.client.messages.stream(params, this.buildOptions(combined.signal));
        stream.on("text", (delta: string) => this.emit({ type: "assistant_delta", text: delta }));
        let compacting = false;
        stream.on("streamEvent", (ev) => {
          if (ev.type === "content_block_start" && ev.content_block?.type === "compaction" && !compacting) {
            compacting = true;
            this.emit({ type: "notice", text: COMPACT_NOTICE });
          }
        });
        const final = await stream.finalMessage();
        if (!compacting && final.content.some((b) => b.type === "compaction")) this.emit({ type: "notice", text: COMPACT_NOTICE });
        return final;
      } catch (e) {
        if (ac.signal.aborted) return null;
        if (timeout.signal.aborted) throw new Error(`API 요청이 ${Math.round(this.timeouts.requestMs / 1000)}초를 넘었습니다.`);
        // Once the history holds a compaction block, every request must carry the compaction edit.
        if (!this.compactOff && !this.historyHas("compaction") && (e as { status?: unknown })?.status === 400 && /context_management|compact/i.test(errorMessage(e))) {
          this.compactOff = true;
          this.log.error(`compaction rejected by the API; continuing without it: ${errorMessage(e)}`);
          this.hooks.onNotice?.("compaction off");
          if (this.openAssistant) this.emit({ type: "assistant_done" });
          continue;
        }
        // Only before the first response: later, a change to `tools` invalidates the thinking blocks in the history.
        const bad = attempt === 0 && !this.messages.some((m) => m.role === "assistant") ? this.rejectedTool(e, params) : null;
        if (bad) {
          this.dropped.add(bad);
          this.claudeTools = toClaudeTools(this.deps.tools, LOCAL_TOOLS, this.dropped);
          this.log.error(`tool ${bad} rejected by the API; retrying without it: ${errorMessage(e)}`);
          this.hooks.onNotice?.(`dropped ${bad}`);
          if (this.openAssistant) this.emit({ type: "assistant_done" });
          continue;
        }
        throw e;
      } finally {
        clearTimeout(timer);
        combined.signal.removeEventListener("abort", onAbort);
        combined.dispose();
      }
    }
  }

  private historyHas(type: string): boolean {
    return this.messages.some((m) => m.content.some((b) => b.type === type));
  }

  /** For a 400 caused by one tool definition: the tool's name (by name or by `tools.N` index). */
  private rejectedTool(e: unknown, params: RequestParams): string | null {
    if ((e as { status?: unknown })?.status !== 400) return null;
    const msg = errorMessage(e);
    if (!/tool|schema/i.test(msg)) return null;
    const idx = /tools\.(\d+)/.exec(msg);
    if (idx) {
      const t = params.tools[Number(idx[1])];
      if (t && t.name !== "read_skill") return t.name;
    }
    const names = params.tools.map((t) => t.name).filter((n) => n !== "read_skill").sort((a, b) => b.length - a.length);
    for (const n of names) {
      if (new RegExp(`(^|[^A-Za-z0-9_])${n}([^A-Za-z0-9_]|$)`).test(msg)) return n;
    }
    return null;
  }

  private async execTools(blocks: ToolUseBlock[], signal: AbortSignal): Promise<ToolResultBlock[]> {
    const aborted = new Promise<"aborted">((resolve) => {
      if (signal.aborted) resolve("aborted");
      else signal.addEventListener("abort", () => resolve("aborted"), { once: true });
    });
    // Run in parallel; Promise.all keeps the tool_use order for the single user message.
    return Promise.all(
      blocks.map(async (b) => {
        const r = await Promise.race([this.execTool(b, signal), aborted]);
        if (r === "aborted") {
          this.emit({ type: "tool_result", id: b.id, ok: false, summary: ABORTED });
          return { type: "tool_result", tool_use_id: b.id, content: ABORTED, is_error: true } as ToolResultBlock;
        }
        return r;
      }),
    );
  }

  private async execTool(b: ToolUseBlock, signal: AbortSignal): Promise<ToolResultBlock> {
    const args = (b.input && typeof b.input === "object" ? b.input : {}) as Record<string, unknown>;
    const info = this.toolIndex.get(b.name);
    let kind: ToolKind = info ? classify(info, this.policy) : "write";
    if (kind === "write" && this.confirmAllWrites) kind = "confirm";
    this.emit({ type: "tool_call", id: b.id, name: b.name, args, kind });
    this.log.info(`tool_call ${b.name} kind ${kind} args ${oneLine(JSON.stringify(args), 200)}`);

    const result = (text: string, isError: boolean): ToolResultBlock => {
      const content = truncate(text, RESULT_LIMIT);
      if (!signal.aborted) this.emit({ type: "tool_result", id: b.id, ok: !isError, summary: oneLine(text, SUMMARY_LIMIT) });
      this.log.info(`tool_result ${b.name} ${isError ? "error" : "ok"} ${text.length} chars`);
      return isError ? { type: "tool_result", tool_use_id: b.id, content, is_error: true } : { type: "tool_result", tool_use_id: b.id, content };
    };

    if (!info || this.dropped.has(b.name)) return result(`Unknown tool ${b.name}.`, true);

    if (kind === "confirm") {
      const ok = await this.askConfirm(b.id, b.name, args, signal);
      if (!ok) return result(DENIED, true);
    }

    if (b.name === "read_skill") {
      const r = readSkill(args.name);
      return result(r.text, r.isError);
    }

    try {
      const r = await withTimeout(this.deps.mcp.callTool(b.name, args, this.timeouts.toolMs, signal), this.timeouts.toolMs, b.name, signal);
      return result(r.text, r.isError);
    } catch (e) {
      return result(`Tool call failed: ${errorMessage(e)}`, true);
    }
  }

  private askConfirm(id: string, name: string, args: unknown, signal: AbortSignal): Promise<boolean> {
    return new Promise((resolve) => {
      let settled = false;
      const done = (ok: boolean) => {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        signal.removeEventListener("abort", onAbort);
        this.pending.delete(id);
        this.log.info(`confirm ${name} ${ok ? "approved" : "denied"}`);
        resolve(ok);
      };
      const onAbort = () => done(false);
      const timer = setTimeout(() => done(false), this.timeouts.confirmMs);
      this.pending.set(id, done);
      if (signal.aborted) return done(false);
      signal.addEventListener("abort", onAbort, { once: true });
      this.emit({ type: "confirm_request", id, name, args });
    });
  }
}
