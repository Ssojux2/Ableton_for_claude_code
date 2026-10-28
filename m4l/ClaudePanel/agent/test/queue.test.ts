import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent } from "../src/agent";
import { parseUiMessage } from "../src/ui";
import { CFG, FakeClient, FakeMcp, FakeUi, HANG, msg, text, TOOLS } from "./helpers";

const wait = (ms = 20) => new Promise((r) => setTimeout(r, ms));

/** Text of the last user text block of each request (the typed message). */
function typed(client: FakeClient): string[] {
  return client.calls.map((c) => {
    const last = c.params.messages.at(-1)!;
    return String(last.content.at(-1)!.text);
  });
}

test("queue: a message sent while busy runs after the current turn", async () => {
  let release!: () => void;
  const gate = new Promise<void>((r) => (release = r));
  let first = true;
  const mcp = new FakeMcp({
    get_session_overview: async () => {
      if (first) {
        first = false;
        await gate;
      }
      return { text: "{}", isError: false };
    },
  });
  const client = new FakeClient([msg([text("a")], "end_turn"), msg([text("b")], "end_turn")]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp, ui, cfg: CFG, tools: TOOLS });
  const busy: boolean[] = [];
  (agent as unknown as { hooks: { onBusy(b: boolean): void } }).hooks.onBusy = (b) => busy.push(b);

  const p = agent.submit("one");
  await agent.submit("two");
  assert.deepEqual(agent.queueEvent().items.map((q) => q.text), ["two"]);
  assert.equal(ui.ofType("error").length, 0);
  release();
  await p;

  assert.deepEqual(typed(client), ["one", "two"]);
  assert.deepEqual(agent.queueEvent().items, []);
  assert.deepEqual(busy, [true, false], "one busy period for both turns");
  assert.deepEqual(ui.ofType("user_message").map((e) => e.text), ["one", "two"]);
  assert.deepEqual(agent.history().filter((h) => h.kind === "user").map((h) => (h as { text: string }).text), ["one", "two"]);
});

test("queue: send now interrupts the running turn and runs the message next", async () => {
  const client = new FakeClient([HANG, msg([text("b")], "end_turn"), msg([text("c")], "end_turn")]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.submit("long task");
  await wait();
  await agent.submit("later");
  await agent.submit("redirect", undefined, "now");
  assert.deepEqual(agent.queueEvent().items.map((q) => q.text), ["redirect", "later"]);
  await p;
  assert.deepEqual(typed(client), ["long task", "redirect", "later"]);
  assert.ok(ui.ofType("error").some((e) => /새 메시지/.test(e.message)));
  assert.equal(agent.isBusy, false);
});

test("queue: sendNow on a queued item moves it first and interrupts", async () => {
  const client = new FakeClient([HANG, msg([text("x")], "end_turn")]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.submit("long task");
  await wait();
  await agent.submit("a");
  await agent.submit("b");
  const b = agent.queueEvent().items[1];
  agent.sendNow(b.id);
  await p;
  assert.deepEqual(typed(client), ["long task", "b", "a"]);
});

test("queue: cancel removes a queued message", async () => {
  const client = new FakeClient([HANG, msg([text("x")], "end_turn")]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.submit("long task");
  await wait();
  await agent.submit("a");
  await agent.submit("b");
  agent.cancelQueued(agent.queueEvent().items[0].id);
  assert.deepEqual(agent.queueEvent().items.map((q) => q.text), ["b"]);
  agent.sendNow(agent.queueEvent().items[0].id);
  await p;
  assert.deepEqual(typed(client), ["long task", "b"]);
});

test("queue: Stop drops the queue and returns the messages (with images) to the input", async () => {
  const client = new FakeClient([HANG]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.submit("long task");
  await wait();
  const img = { media_type: "image/png", data: "QUJD" };
  await agent.submit("a");
  await agent.submit("b", [img]);
  agent.abort();
  await p;
  assert.equal(client.calls.length, 1);
  const last = ui.ofType("queue").at(-1)!;
  assert.deepEqual(last.items, []);
  assert.deepEqual(last.restored, [{ text: "a" }, { text: "b", images: [img] }]);
  assert.ok(ui.ofType("error").some((e) => e.message === "사용자가 중단했습니다."));
});

test("queue: invalid images are refused at once, not queued", async () => {
  const client = new FakeClient([HANG]);
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  const p = agent.submit("long task");
  await wait();
  await agent.submit("bad", [{ media_type: "image/tiff", data: "QUJD" }]);
  assert.deepEqual(agent.queueEvent().items, []);
  assert.equal(ui.ofType("error").length, 1);
  agent.abort();
  await p;
});

test("parseUiMessage: send mode and queue actions", () => {
  assert.deepEqual(parseUiMessage('{"type":"user","text":"a","mode":"now"}'), { type: "user", text: "a", mode: "now" });
  assert.deepEqual(parseUiMessage('{"type":"user","text":"a","mode":"queue"}'), { type: "user", text: "a" });
  assert.deepEqual(parseUiMessage('{"type":"queue_now","id":"q3"}'), { type: "queue_now", id: "q3" });
  assert.deepEqual(parseUiMessage('{"type":"queue_cancel","id":"q3"}'), { type: "queue_cancel", id: "q3" });
  assert.equal(parseUiMessage('{"type":"queue_cancel"}'), null);
});
