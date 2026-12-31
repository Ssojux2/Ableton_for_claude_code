import assert from "node:assert/strict";
import { test } from "node:test";
import html from "../../ui/index.html";
import { KEY_MESSAGES } from "../src/keys";
import { FAKE_KEY, PREFIX } from "./helpers";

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

test("the page script parses", () => {
  const script = /<script>([\s\S]*)<\/script>/.exec(html);
  assert.ok(script);
  assert.doesNotThrow(() => new Function(script[1]));
});

test("key input: password field, no form, no key prefix in the page", () => {
  const tag = /<input[^>]*id="keyInput"[^>]*>/.exec(html)?.[0] ?? "";
  assert.match(tag, /type="password"/);
  assert.match(tag, /autocomplete="off"/);
  assert.doesNotMatch(html, /<form/i);
  assert.ok(!html.includes(PREFIX));
  assert.ok(html.includes(KEY_MESSAGES.invalid_format) && html.includes(KEY_MESSAGES.write_disabled), "same texts as the agent");
});

test("saveKey empties the input before anything else and keeps the key out of storage, console and chat", () => {
  const src = pageFunction("saveKey");
  const cleared = src.indexOf('keyInput.value = ""');
  assert.ok(cleared > 0 && cleared < src.indexOf("send("));
  assert.ok(cleared < src.indexOf("test(v)"));
  for (const bad of ["insertText(", "localStorage", "sessionStorage", "console."]) assert.ok(!src.includes(bad), bad);
});

test("clearKey needs a second click and never moves the focus", () => {
  const src = pageFunction("clearKey");
  assert.doesNotMatch(src, /focus/i);
  assert.match(src, /setTimeout\(disarmKeyClear, 5000\)/);
  // A double click must not count as both clicks.
  assert.ok(src.indexOf("keyClearArmedAt < 700) return") > 0 && src.indexOf("keyClearArmedAt < 700) return") < src.indexOf("send("));
  assert.match(src, /type: "key_clear"/);
});

test("a pasted key goes into the key input, not into the chat input", () => {
  assert.doesNotMatch(pageFunction("insertKeyText"), /\binput\./);
  assert.match(pageFunction("pasteFromNode"), /insertKeyText/);
  assert.match(html, /pasteFromNode\(document\.activeElement === keyInput\)/);
  assert.doesNotMatch(pageFunction("renderKeyPanel"), /focus/i);
});

test("the chat send button holds back a message with a key", () => {
  const src = pageFunction("submit");
  const re = /if \(\/(sk-.+?)\/\.test\(text\)\)/.exec(src);
  assert.ok(re);
  assert.match(FAKE_KEY, new RegExp(re[1]));
  assert.ok(re.index < src.indexOf("send(msg)"));
});
