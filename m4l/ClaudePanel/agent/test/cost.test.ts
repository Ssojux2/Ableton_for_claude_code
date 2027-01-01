import assert from "node:assert/strict";
import { test } from "node:test";
import { computeCost } from "../src/cost";

test("in 10k, out 2k, cache read 50k = 0.04 + 0.04 + 0.01", () => {
  const c = computeCost({ input_tokens: 10_000, output_tokens: 2_000, cache_read_input_tokens: 50_000, cache_creation_input_tokens: 0 }, "claude-opus-5-6");
  assert.equal(c!.toFixed(6), "0.090000");
});

test("cache writes at $5/MTok, null fields count as zero", () => {
  const c = computeCost({ input_tokens: 0, output_tokens: 0, cache_read_input_tokens: null, cache_creation_input_tokens: 200_000 }, "claude-opus-5-6");
  assert.equal(c!.toFixed(6), "1.000000");
});

test("unknown model -> null", () => {
  assert.equal(computeCost({ input_tokens: 1, output_tokens: 1 }, "claude-unknown-9"), null);
});

test("Opus 5.5 keeps its price: it can be set with ABLETON_CC_MODEL", () => {
  const usage = { input_tokens: 10_000, output_tokens: 2_000, cache_read_input_tokens: 50_000, cache_creation_input_tokens: 1_000 };
  assert.equal(computeCost(usage, "claude-opus-5-5")!.toFixed(6), "0.095000");
  assert.equal(computeCost(usage, "claude-opus-5-5"), computeCost(usage, "claude-opus-5-6"));
});
