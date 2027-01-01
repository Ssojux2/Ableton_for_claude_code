import assert from "node:assert/strict";
import type {
  AgentEvent,
  AnthropicLike,
  ContentBlock,
  McpLike,
  StreamEventLike,
  MessageLike,
  MessageParam,
  RequestOptions,
  RequestParams,
  StreamLike,
  ToolCallResult,
} from "../src/agent";
import type { UsageLike } from "../src/cost";
import type { ToolInfo } from "../src/tools";

// Built with join() so the key prefix literal never lands in the repo or in dist-test.
export const PREFIX = ["sk", "ant"].join("-");
export const FAKE_KEY = [PREFIX, "api03", "FAKEFAKEFAKE", "test", "only", "0000"].join("-");

export const HANG = Symbol("hang");
export type Step = MessageLike | Error | typeof HANG | ((params: RequestParams) => MessageLike | Error | typeof HANG);

export function msg(content: ContentBlock[], stop_reason: string, usage: UsageLike = { input_tokens: 100, output_tokens: 10 }): MessageLike {
  return { id: `msg_${Math.random().toString(36).slice(2, 8)}`, model: "claude-opus-5-6", content, stop_reason, usage };
}

export const thinking = (sig = "sig"): ContentBlock => ({ type: "thinking", thinking: "", signature: sig });
export const text = (t: string): ContentBlock => ({ type: "text", text: t });
export const toolUse = (id: string, name: string, input: Record<string, unknown> = {}): ContentBlock => ({ type: "tool_use", id, name, input });

class AbortError extends Error {
  constructor() {
    super("Request was aborted.");
    this.name = "APIUserAbortError";
  }
}

class FakeStream implements StreamLike {
  private textFns: Array<(d: string) => void> = [];
  private eventFns: Array<(e: StreamEventLike) => void> = [];
  private rejectFn: ((e: Error) => void) | null = null;
  private done: Promise<MessageLike>;

  constructor(step: MessageLike | Error | typeof HANG, signal?: AbortSignal) {
    this.done = new Promise<MessageLike>((resolve, reject) => {
      this.rejectFn = reject;
      if (signal?.aborted) return reject(new AbortError());
      signal?.addEventListener("abort", () => reject(new AbortError()), { once: true });
      if (step === HANG) return; // resolves only through abort
      setImmediate(() => {
        if (step instanceof Error) return reject(step);
        for (const b of step.content) {
          for (const fn of this.eventFns) fn({ type: "content_block_start", content_block: { type: b.type } });
          if (b.type === "text") for (const fn of this.textFns) fn(String(b.text));
        }
        resolve(step);
      });
    });
    this.done.catch(() => undefined);
  }

  on(event: "text", fn: (d: string) => void): this;
  on(event: "streamEvent", fn: (e: StreamEventLike) => void): this;
  on(event: "text" | "streamEvent", fn: ((d: string) => void) | ((e: StreamEventLike) => void)): this {
    if (event === "text") this.textFns.push(fn as (d: string) => void);
    else this.eventFns.push(fn as (e: StreamEventLike) => void);
    return this;
  }

  finalMessage(): Promise<MessageLike> {
    return this.done;
  }

  abort(): void {
    this.rejectFn?.(new AbortError());
  }
}

export interface RecordedCall {
  params: RequestParams;
  headers: Record<string, string> | undefined;
  hasSignal: boolean;
}

/** Scripted Anthropic client: each stream() call consumes the next step (the last one repeats). */
export class FakeClient implements AnthropicLike {
  readonly calls: RecordedCall[] = [];
  private i = 0;
  constructor(private readonly steps: Step[]) {}

  messages = {
    stream: (params: RequestParams, options: RequestOptions): StreamLike => {
      this.calls.push({ params: structuredClone(params), headers: options.headers ? { ...options.headers } : undefined, hasSignal: !!options.signal });
      let step = this.steps[Math.min(this.i++, this.steps.length - 1)];
      if (typeof step === "function") step = step(params);
      return new FakeStream(step, options.signal);
    },
  };
}

export type Handler = (args: Record<string, unknown>, signal?: AbortSignal) => ToolCallResult | Promise<ToolCallResult>;

export class FakeMcp implements McpLike {
  readonly calls: Array<{ name: string; args: Record<string, unknown> }> = [];
  constructor(public handlers: Record<string, Handler> = {}) {}

  async callTool(name: string, args: Record<string, unknown>, _timeoutMs?: number, signal?: AbortSignal): Promise<ToolCallResult> {
    this.calls.push({ name, args });
    const h = this.handlers[name];
    if (h) return h(args, signal);
    if (name === "get_session_overview") return { text: '{"tempo":120,"tracks":[]}', isError: false };
    return { text: JSON.stringify({ ok: true, tool: name, args }), isError: false };
  }

  callsOf(name: string) {
    return this.calls.filter((c) => c.name === name);
  }
}

export class FakeUi {
  readonly events: AgentEvent[] = [];
  onEvent: ((ev: AgentEvent) => void) | null = null;
  emit(ev: AgentEvent): void {
    this.events.push(ev);
    this.onEvent?.(ev);
  }
  ofType<T extends AgentEvent["type"]>(type: T): Extract<AgentEvent, { type: T }>[] {
    return this.events.filter((e) => e.type === type) as Extract<AgentEvent, { type: T }>[];
  }
}

/**
 * The API rejects a request unless every tool_use is answered in the next message, and every
 * tool_result answers a tool_use of the message before it.
 */
export function assertToolPairs(messages: MessageParam[]): void {
  const ids = (m: MessageParam | undefined, role: MessageParam["role"], type: string, key: string): string[] =>
    m?.role === role ? m.content.filter((b) => b.type === type).map((b) => String(b[key])) : [];
  for (let i = 0; i <= messages.length; i++) {
    const uses = ids(messages[i - 1], "assistant", "tool_use", "id");
    const results = ids(messages[i], "user", "tool_result", "tool_use_id");
    assert.deepEqual(results.sort(), uses.sort(), `tool_result ids of message ${i} match the tool_use ids before it`);
  }
}

/** assertToolPairs on every request that was sent and on the history as it stands now. */
export function assertHistoryValid(client: FakeClient, agent: { messages: MessageParam[] }): void {
  for (const c of client.calls) assertToolPairs(c.params.messages);
  assertToolPairs(agent.messages);
}

/**
 * What the API checks on a thinking block that comes back: `system`, `tools` and every message before it are as
 * they were. Messages after the last response may go (a rejected user message has no thinking after it).
 */
export function assertPrefixKept(client: FakeClient): void {
  const json = (v: unknown) => JSON.stringify(v);
  for (let i = 1; i < client.calls.length; i++) {
    const a = client.calls[i - 1].params;
    const b = client.calls[i].params;
    assert.equal(json(b.system), json(a.system), `system of request ${i}`);
    assert.equal(json(b.tools), json(a.tools), `tools of request ${i}`);
    const kept = a.messages.map((m) => m.role).lastIndexOf("assistant") + 1;
    assert.equal(json(b.messages.slice(0, kept)), json(a.messages.slice(0, kept)), `history of request ${i}`);
    // A new response is bound to everything that was sent for it.
    if (b.messages[a.messages.length]?.role === "assistant") {
      assert.equal(json(b.messages.slice(0, a.messages.length)), json(a.messages), `history before the response to request ${i - 1}`);
    }
  }
}

const read = { readOnlyHint: true };
const write = { readOnlyHint: false, destructiveHint: false };
const destructive = { readOnlyHint: false, destructiveHint: true };
const schema = (props: Record<string, unknown> = {}) => ({ type: "object", properties: props });

/** A slice of the real MCP tool list, deliberately unsorted. */
export const TOOLS: ToolInfo[] = [
  { name: "set_track", description: "Set track props", inputSchema: schema({ track: { type: "integer" } }), annotations: write },
  { name: "get_session_overview", description: "Overview", inputSchema: schema(), annotations: read },
  { name: "delete_track", description: "Delete a track", inputSchema: schema({ track: { type: "integer" } }), annotations: destructive },
  { name: "set_session_state", description: "Set tempo etc.", inputSchema: schema({ tempo: { type: "number" } }), annotations: write },
  { name: "lom_set", description: "Set a LOM property", inputSchema: schema(), annotations: write },
  { name: "get_track", description: "Read a track", inputSchema: schema({ track: { type: "integer" } }), annotations: read },
  { name: "batch", description: "Batch writes", inputSchema: schema(), annotations: write },
];

export const CFG = { model: "claude-opus-5-6", effort: "high", maxIter: 0, fallbacks: true };

export const tick = () => new Promise((r) => setImmediate(r));
