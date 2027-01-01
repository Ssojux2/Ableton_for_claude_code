// USD per million tokens (docs/design/phase-5.md 4.2; claude-api skill shared/model-migration.md
// "Migrating to Claude Opus 5.5" -> Pricing: $4 / $20, 5-minute cache writes $5, cache reads $0.20;
// "Migrating to Claude Opus 5.6": same prices). Opus 5.5 stays: ABLETON_CC_MODEL can select it, and fallbacks run on it.
export interface Price {
  input: number;
  output: number;
  cacheRead: number;
  cacheWrite: number;
}

export const PRICES: Record<string, Price> = {
  "claude-opus-5-6": { input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5 },
  "claude-opus-5-5": { input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5 },
};

/** Field names as on Anthropic `Message.usage`. */
export interface UsageLike {
  input_tokens?: number | null;
  output_tokens?: number | null;
  cache_read_input_tokens?: number | null;
  cache_creation_input_tokens?: number | null;
  /** With the compaction beta: one entry per sampling step. Top-level counts exclude `compaction` entries. */
  iterations?: Array<{ type: string } & Omit<UsageLike, "iterations">> | null;
}

/** Token totals kept by the agent and sent to the UI. */
export interface Tokens {
  input: number;
  output: number;
  cacheRead: number;
  cacheWrite: number;
}

export function zeroTokens(): Tokens {
  return { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 };
}

export function toTokens(usage: UsageLike | null | undefined): Tokens {
  return {
    input: usage?.input_tokens ?? 0,
    output: usage?.output_tokens ?? 0,
    cacheRead: usage?.cache_read_input_tokens ?? 0,
    cacheWrite: usage?.cache_creation_input_tokens ?? 0,
  };
}

/** Tokens of the server-side compaction steps in one response (billed, but not part of the top-level usage). */
export function compactionTokens(usage: UsageLike | null | undefined): Tokens {
  let t = zeroTokens();
  for (const it of usage?.iterations ?? []) if (it.type === "compaction") t = addTokens(t, toTokens(it));
  return t;
}

export function addTokens(a: Tokens, b: Tokens): Tokens {
  return {
    input: a.input + b.input,
    output: a.output + b.output,
    cacheRead: a.cacheRead + b.cacheRead,
    cacheWrite: a.cacheWrite + b.cacheWrite,
  };
}

export function tokensCost(t: Tokens, model: string): number | null {
  const p = PRICES[model];
  if (!p) return null;
  return (t.input * p.input + t.output * p.output + t.cacheRead * p.cacheRead + t.cacheWrite * p.cacheWrite) / 1e6;
}

/** Cost in USD of one response's usage, or null when the model has no price entry. */
export function computeCost(usage: UsageLike | null | undefined, model: string): number | null {
  return tokensCost(toTokens(usage), model);
}
