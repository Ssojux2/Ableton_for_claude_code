import assert from "node:assert/strict";
import { test } from "node:test";
import html from "../../ui/index.html";
import { KEY_CLEARED, KEY_MESSAGES, KEY_SAVED, KEY_SAVED_SHADOWED } from "../src/keys";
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

/** Runs the page's own key panel functions on stand-in elements. */
function keyPanelPage(lastSeq = 1) {
  const els: Record<string, { hidden: boolean; textContent: string; className: string; innerHTML: string; disabled: boolean }> = {};
  const $ = (id: string) => (els[id] ??= { hidden: false, textContent: "", className: "", innerHTML: "", disabled: false });
  const hints: unknown[][] = [];
  const focused: string[] = [];
  const names = ["keyMsg", "keyStatusText", "renderKeyPanel", "disarmKeyClear", "keyResult"];
  const page = new Function(
    "$", "hint", "input", "esc",
    `var keySeq = ${lastSeq}, keySourceSeen = null, keyClearTimer = null, KEY_READONLY = "read only";
    ${names.map((n) => pageFunction(n) + "\n  }").join("\n")}
    return { renderKeyPanel: renderKeyPanel, keyResult: keyResult, keyMsg: keyMsg };`,
  )($, (...a: unknown[]) => hints.push(a), { focus: () => focused.push("input") }, String) as Record<
    "renderKeyPanel" | "keyResult" | "keyMsg",
    (...a: unknown[]) => void
  >;
  const state = (keySource: string, keyStored: boolean) => page.renderKeyPanel({ keySource, keyStored, keyWritable: true, keyHelp: "" });
  return { ...page, $, hints, focused, state };
}

test("a saved key closes the key panel; the message moves to the hint line and the focus to the chat input", () => {
  for (const [source, message] of [["keychain", KEY_SAVED], ["env", KEY_SAVED_SHADOWED]]) {
    const p = keyPanelPage();
    p.$("keyPanel").hidden = true;
    p.state("missing", false);
    assert.equal(p.$("keyPanel").hidden, false, "opens by itself without a key");
    p.keyMsg("저장하는 중…");
    // The agent sends state first, then key_result.
    p.state(source, true);
    assert.equal(p.$("keyPanel").hidden, false, "state alone does not close it");
    p.keyResult({ id: "k1", op: "set", ok: true, message, keySource: source, keyStored: true });
    assert.equal(p.$("keyPanel").hidden, true);
    assert.equal(p.$("keyMsg").textContent, "");
    assert.deepEqual(p.hints, [[message, "ok"]]);
    assert.deepEqual(p.focused, ["input"]);
    p.state(source, true);
    assert.equal(p.$("keyPanel").hidden, true, "later states leave it closed");
    p.state("missing", false);
    assert.equal(p.$("keyPanel").hidden, false, "opens again when the key goes missing");
  }
});

test("a failed save and a clear leave the key panel open with the message in it", () => {
  for (const ev of [
    { op: "set", ok: false, message: KEY_MESSAGES.keychain_failed, cls: "err" },
    { op: "clear", ok: true, message: KEY_CLEARED, cls: "ok" },
    { op: "clear", ok: false, message: KEY_MESSAGES.busy, cls: "err" },
  ]) {
    const p = keyPanelPage();
    p.keyResult({ id: "k1", ...ev });
    assert.equal(p.$("keyPanel").hidden, false);
    assert.equal(p.$("keyMsg").textContent, ev.message);
    assert.equal(p.$("keyMsg").className, ev.cls);
    assert.deepEqual(p.hints, []);
    assert.deepEqual(p.focused, []);
  }
});

test("the success of an earlier save does not close the panel on a later one", () => {
  const p = keyPanelPage(2);
  p.keyResult({ id: "k1", op: "set", ok: true, message: KEY_SAVED });
  assert.equal(p.$("keyPanel").hidden, false);
  assert.deepEqual([p.hints, p.focused], [[], []]);
  p.keyResult({ id: "k2", op: "set", ok: false, message: KEY_MESSAGES.keychain_failed });
  assert.equal(p.$("keyPanel").hidden, false);
  assert.equal(p.$("keyMsg").textContent, KEY_MESSAGES.keychain_failed, "the last answer is on screen");
  p.keyResult({ id: "k2", op: "set", ok: true, message: KEY_SAVED });
  assert.equal(p.$("keyPanel").hidden, true);
});

test("key_result goes through keyResult and the hint line can show a success", () => {
  assert.match(html, /case "key_result": keyResult\(ev\); break;/);
  assert.match(pageFunction("hint"), /kind === "ok"/);
  assert.match(html, /#hint\.ok \{/);
});

/** Runs the page's update box and socket-close functions on stand-in elements. */
function updatePage() {
  interface El { hidden: boolean; textContent: string; className: string; children: El[]; appendChild(c: El): void }
  const el = (): El => ({ hidden: false, textContent: "", className: "", children: [], appendChild(c) { this.children.push(c); } });
  const els: Record<string, El> = {};
  const $ = (id: string) => (els[id] ??= el());
  const timers: unknown[] = [];
  const page = new Function(
    "$", "document", "setTimeout", "connect",
    `var restarting = false, retry = 0;
    ${["renderUpdate", "socketClosed"].map((n) => pageFunction(n) + "\n  }").join("\n")}
    return { renderUpdate: renderUpdate, socketClosed: socketClosed };`,
  )($, { createElement: el }, (f: unknown) => timers.push(f), "connect") as { renderUpdate(ev: unknown): void; socketClosed(): void };
  return { ...page, $, timers };
}

test("renderUpdate writes the lines as text and hides the close button while running", () => {
  assert.doesNotMatch(pageFunction("renderUpdate"), /innerHTML/);
  assert.match(html, /case "update": renderUpdate\(ev\); break;/);
  const p = updatePage();
  p.$("update").hidden = true;
  p.renderUpdate({ running: true, lines: ["<b>x</b>"] });
  assert.deepEqual([p.$("update").hidden, p.$("updateClose").hidden], [false, true]);
  assert.deepEqual(p.$("updateLines").children.map((c) => c.textContent), ["<b>x</b>"]);
  p.renderUpdate({ running: false, lines: [] });
  assert.equal(p.$("updateClose").hidden, false);
});

test("the page never sends an update message", () => {
  assert.doesNotMatch(html, /send\(\s*\{[^}]*type:\s*["']update["']/);
  assert.doesNotMatch(html, /type:\s*["']update["']/);
});

test("a closed socket reconnects, except while the agent restarts", () => {
  const src = pageFunction("socketClosed");
  assert.ok(src.indexOf("if (restarting)") > 0 && src.indexOf("if (restarting)") < src.indexOf("setTimeout(connect"));
  assert.match(html, /ws\.onclose = socketClosed;/);
  const p = updatePage();
  p.socketClosed();
  assert.equal(p.timers.length, 1);
  p.renderUpdate({ running: true, restarting: true, lines: [] });
  p.socketClosed();
  assert.equal(p.timers.length, 1);
  assert.match(p.$("statusText").textContent, /Open chat/);
  p.renderUpdate({ running: false, restarting: false, lines: [] });
  p.socketClosed();
  assert.equal(p.timers.length, 2, "the restart did not happen: reconnect again");
});
