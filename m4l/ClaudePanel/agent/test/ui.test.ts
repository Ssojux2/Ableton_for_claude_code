import assert from "node:assert/strict";
import { connect } from "node:net";
import { test } from "node:test";
import WebSocket from "ws";
import { HttpUi, parseUiMessage } from "../src/ui";

function open(url: string, origin?: string): Promise<{ ws: WebSocket; first: Promise<unknown> } | { error: string }> {
  return new Promise((resolve) => {
    const ws = new WebSocket(url, origin ? { origin } : {});
    const first = new Promise((r) => ws.once("message", (d) => r(JSON.parse(d.toString()))));
    ws.once("open", () => resolve({ ws, first }));
    ws.once("unexpected-response", (_req, res) => resolve({ error: `HTTP ${res.statusCode}` }));
    ws.once("error", (e) => resolve({ error: e.message }));
  });
}

test("HttpUi: page, nonce-gated WebSocket, state on connect, messages", async () => {
  const ui = new HttpUi({ html: "<!doctype html><title>Claude Panel</title>" });
  const { port, url } = await ui.start();
  try {
    assert.ok(port > 0);
    assert.match(url, new RegExp(`^http://127\\.0\\.0\\.1:${port}/\\?k=[0-9a-f]{32}$`));

    const page = await fetch(`http://127.0.0.1:${port}/`);
    assert.equal(page.status, 200);
    assert.match(page.headers.get("content-type") ?? "", /text\/html/);
    assert.match(await page.text(), /Claude Panel/);
    assert.equal((await fetch(`http://127.0.0.1:${port}/other`)).status, 404);

    const received: unknown[] = [];
    ui.onConnect((ws) => ui.send(ws, { type: "state", status: "ready" }));
    ui.onMessage((m) => received.push(m));

    const ws0 = `ws://127.0.0.1:${port}/`;
    assert.ok("error" in (await open(ws0)), "no nonce rejected");
    assert.ok("error" in (await open(`${ws0}?k=deadbeef`)), "wrong nonce rejected");
    assert.ok("error" in (await open(`${ws0}?k=${ui.nonce}`, "http://evil.example")), "foreign origin rejected");

    const ok = await open(`${ws0}?k=${ui.nonce}`, `http://127.0.0.1:${port}`);
    assert.ok("ws" in ok);
    assert.deepEqual(await ok.first, { type: "state", status: "ready" });
    ok.ws.send(JSON.stringify({ type: "user", text: "템포 100" }));
    ok.ws.send(JSON.stringify({ type: "confirm", id: "t1", ok: true }));
    ok.ws.send("not json");
    ok.ws.send(JSON.stringify({ type: "settings", confirmAllWrites: true }));
    const got = new Promise((r) => ok.ws.once("message", (d) => r(JSON.parse(d.toString()))));
    await new Promise((r) => setTimeout(r, 50));
    ui.broadcast({ type: "assistant_delta", text: "hi" });
    assert.deepEqual(await got, { type: "assistant_delta", text: "hi" });
    assert.deepEqual(received, [
      { type: "user", text: "템포 100" },
      { type: "confirm", id: "t1", ok: true },
      { type: "settings", confirmAllWrites: true },
    ]);
    ok.ws.close();
  } finally {
    await ui.close();
  }
});

test("parseUiMessage validates shapes", () => {
  assert.equal(parseUiMessage('{"type":"user"}'), null);
  assert.equal(parseUiMessage('{"type":"rm -rf"}'), null);
  assert.deepEqual(parseUiMessage('{"type":"abort"}'), { type: "abort" });
  assert.deepEqual(parseUiMessage('{"type":"confirm","id":"x","ok":"yes"}'), { type: "confirm", id: "x", ok: false });
});

test("HttpUi clipboard bridge: clipboard_read / clipboard_write over the nonce-gated socket", async () => {
  const writes: string[] = [];
  let mode: "text" | "image" | "fail" = "text";
  const clipboard = {
    async read() {
      if (mode === "fail") throw new Error("osascript failed");
      return mode === "text" ? { text: "붙여넣기 텍스트" } : { image: { media_type: "image/png" as const, data: "QUJD", width: 2, height: 1 } };
    },
    async write(t: string) {
      if (t === "boom") throw new Error("pbcopy failed");
      writes.push(t);
    },
  };
  const lines: string[] = [];
  const ui = new HttpUi({ html: "<p>x</p>", clipboard, log: { info: (m) => lines.push(m), error: (m) => lines.push(m) } });
  const { port } = await ui.start();
  const forwarded: unknown[] = [];
  ui.onMessage((m) => forwarded.push(m));
  try {
    assert.ok("error" in (await open(`ws://127.0.0.1:${port}/?k=wrong`)), "clipboard needs the nonce like everything else");
    const ws = new WebSocket(`ws://127.0.0.1:${port}/?k=${ui.nonce}`, { origin: `http://127.0.0.1:${port}` });
    const inbox: Array<Record<string, unknown>> = [];
    const waiters: Array<() => void> = [];
    ws.on("message", (d) => {
      inbox.push(JSON.parse(d.toString()));
      waiters.shift()?.();
    });
    await new Promise((r) => ws.once("open", r));
    const next = () => new Promise<Record<string, unknown>>((r) => (inbox.length ? r(inbox.shift()!) : waiters.push(() => r(inbox.shift()!))));

    ws.send(JSON.stringify({ type: "clipboard_read", id: "r1" }));
    assert.deepEqual(await next(), { type: "clipboard", id: "r1", text: "붙여넣기 텍스트" });
    mode = "image";
    ws.send(JSON.stringify({ type: "clipboard_read", id: 7 }));
    assert.deepEqual(await next(), { type: "clipboard", id: "7", image: { media_type: "image/png", data: "QUJD", width: 2, height: 1 } });
    mode = "fail";
    ws.send(JSON.stringify({ type: "clipboard_read", id: "r3" }));
    assert.deepEqual(await next(), { type: "clipboard", id: "r3", error: "osascript failed" });

    ws.send(JSON.stringify({ type: "clipboard_write", text: "no ack wanted" }));
    ws.send(JSON.stringify({ type: "clipboard_write", text: "복사", id: "w1" }));
    assert.deepEqual(await next(), { type: "clipboard", id: "w1", ok: true });
    ws.send(JSON.stringify({ type: "clipboard_write", text: "boom", id: "w2" }));
    assert.deepEqual(await next(), { type: "clipboard", id: "w2", error: "pbcopy failed" });
    assert.deepEqual(writes, ["no ack wanted", "복사"]);
    assert.deepEqual(forwarded, [], "clipboard messages are handled by HttpUi, not forwarded to the agent");

    // a large user message with images passes the payload limit and keeps its images
    const data = "A".repeat(3 << 20);
    ws.send(JSON.stringify({ type: "user", text: "img", images: [{ media_type: "image/png", data, thumb: "data:image/png;base64,QUJD" }] }));
    await new Promise((r) => setTimeout(r, 100));
    assert.equal(forwarded.length, 1);
    const u = forwarded[0] as { images: Array<{ data: string; thumb: string }> };
    assert.equal(u.images[0].data.length, data.length);
    assert.equal(u.images[0].thumb, "data:image/png;base64,QUJD");

    const log = lines.join("\n");
    assert.match(log, /clipboard_read: text 8 chars, no image/);
    assert.ok(!log.includes("붙여넣기") && !log.includes("복사"), "no clipboard content in the log");
    ws.close();
  } finally {
    await ui.close();
  }
});

test("HttpUi without a clipboard answers with an error", async () => {
  const ui = new HttpUi({ html: "<p>x</p>" });
  const { port } = await ui.start();
  try {
    const ok = await open(`ws://127.0.0.1:${port}/?k=${ui.nonce}`);
    assert.ok("ws" in ok);
    ok.ws.send(JSON.stringify({ type: "clipboard_read", id: "a" }));
    assert.deepEqual(await ok.first, { type: "clipboard", id: "a", error: "clipboard bridge unavailable" });
    ok.ws.close();
  } finally {
    await ui.close();
  }
});

test("parseUiMessage: clipboard and image shapes", () => {
  assert.deepEqual(parseUiMessage('{"type":"clipboard_read","id":"x"}'), { type: "clipboard_read", id: "x" });
  assert.equal(parseUiMessage('{"type":"clipboard_read"}'), null);
  assert.deepEqual(parseUiMessage('{"type":"clipboard_write","text":"t"}'), { type: "clipboard_write", text: "t" });
  assert.equal(parseUiMessage('{"type":"clipboard_write","text":5}'), null);
  assert.deepEqual(parseUiMessage('{"type":"user","text":"a","images":[]}'), { type: "user", text: "a" });
  assert.equal(parseUiMessage('{"type":"user","text":"a","images":"x"}'), null);
  assert.deepEqual(parseUiMessage('{"type":"user","text":"","images":[{"media_type":"image/png","data":"QUJD"},{"data":1}]}'), {
    type: "user",
    text: "",
    images: [
      { media_type: "image/png", data: "QUJD" },
      { media_type: "", data: "" },
    ],
  });
});

/** Sends one request byte for byte (fetch normalizes the path and sets Host) and returns the status code. */
function rawStatus(port: number, requestLine: string, host: string): Promise<number> {
  return new Promise((resolve, reject) => {
    const s = connect(port, "127.0.0.1", () => s.write(`${requestLine}\r\nHost: ${host}\r\nConnection: close\r\n\r\n`));
    let data = "";
    s.on("data", (d) => (data += d));
    s.on("end", () => resolve(Number(/^HTTP\/1\.1 (\d+)/.exec(data)?.[1])));
    s.on("error", reject);
    s.setTimeout(2000, () => s.destroy(new Error(`no answer to ${requestLine}`)));
  });
}

test("HttpUi: an unparsable request target is a 400, a bad Host a 403, and the server keeps running", async () => {
  const ui = new HttpUi({ html: "<p>x</p>" });
  const { port } = await ui.start();
  const host = `127.0.0.1:${port}`;
  try {
    assert.equal(await rawStatus(port, "GET // HTTP/1.1", host), 400);
    assert.equal(await rawStatus(port, "GET / HTTP/1.1", host), 200);
    assert.equal(await rawStatus(port, "GET / HTTP/1.1", "evil.example"), 403);
    assert.equal(await rawStatus(port, "GET // HTTP/1.1", "evil.example"), 403, "Host is checked first");
    assert.equal(await rawStatus(port, "GET / HTTP/1.1", host), 200);
  } finally {
    await ui.close();
  }
});

test("parseUiMessage: key_set and key_clear shapes", () => {
  assert.deepEqual(parseUiMessage('{"type":"key_set","id":1,"key":"abc"}'), { type: "key_set", id: "1", key: "abc" });
  assert.equal(parseUiMessage('{"type":"key_set","key":"abc"}'), null);
  assert.equal(parseUiMessage('{"type":"key_set","id":"a","key":5}'), null);
  assert.ok(parseUiMessage(JSON.stringify({ type: "key_set", id: "a", key: "x".repeat(1024) })));
  assert.equal(parseUiMessage(JSON.stringify({ type: "key_set", id: "a", key: "x".repeat(1025) })), null);
  assert.deepEqual(parseUiMessage('{"type":"key_clear","id":"b"}'), { type: "key_clear", id: "b" });
  assert.equal(parseUiMessage('{"type":"key_clear"}'), null);
});

test("HttpUi: the answer to key_set goes to the asking socket only", async () => {
  const ui = new HttpUi({ html: "<p>x</p>" });
  const { port } = await ui.start();
  ui.onMessage((m, ws) => {
    if (m.type === "key_set") ui.send(ws, { type: "key_result", id: m.id });
  });
  try {
    const a = await open(`ws://127.0.0.1:${port}/?k=${ui.nonce}`);
    const b = await open(`ws://127.0.0.1:${port}/?k=${ui.nonce}`);
    assert.ok("ws" in a && "ws" in b);
    a.ws.send(JSON.stringify({ type: "key_set", id: "k1", key: "abc" }));
    assert.deepEqual(await a.first, { type: "key_result", id: "k1" });
    ui.broadcast({ type: "after" });
    assert.deepEqual(await b.first, { type: "after" }, "b saw nothing before the broadcast");
    a.ws.close();
    b.ws.close();
  } finally {
    await ui.close();
  }
});

test("parseUiMessage: the page cannot start an update", () => {
  assert.equal(parseUiMessage('{"type":"update"}'), null);
});
