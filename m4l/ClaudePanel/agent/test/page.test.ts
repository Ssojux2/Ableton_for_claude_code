import assert from "node:assert/strict";
import { test } from "node:test";
import html from "../../ui/index.html";

/** Source of one top-level function of the page script (no DOM harness here). */
function pageFunction(name: string): string {
  const start = html.indexOf(`\n  function ${name}(`);
  assert.ok(start >= 0, `${name} not found in ui/index.html`);
  const end = html.indexOf("\n  }\n", start);
  assert.ok(end > start, `end of ${name} not found`);
  return html.slice(start, end);
}

test("confirmCard never takes the keyboard focus (typing must not approve a deletion) but is scrolled into view", () => {
  const src = pageFunction("confirmCard");
  assert.match(src, /type: "confirm", id: id, ok: true/, "looking at the right function");
  assert.doesNotMatch(src, /focus/i);
  assert.match(src, /log\.scrollTop = log\.scrollHeight/);
});
