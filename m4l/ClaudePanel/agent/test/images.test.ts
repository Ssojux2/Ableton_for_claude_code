import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, MAX_IMAGE_B64, validateImages } from "../src/agent";
import { CFG, FakeClient, FakeMcp, FakeUi, msg, text } from "./helpers";

function setup() {
  const client = new FakeClient([msg([text("ok")], "end_turn")]);
  const ui = new FakeUi();
  const lines: string[] = [];
  const log = { info: (m: string) => lines.push(m), error: (m: string) => lines.push(m) };
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: [], instructions: "x", log });
  return { client, ui, agent, lines };
}

const PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";
const JPG = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==";
const THUMB = `data:image/jpeg;base64,${JPG}`;

test("user turn with images: [snapshot, ...images, text]", async () => {
  const { client, agent, lines, ui } = setup();
  await agent.run("이 화면 봐줘", [
    { media_type: "image/png", data: PNG, thumb: THUMB },
    { media_type: "image/jpeg", data: JPG },
  ]);
  assert.equal(ui.ofType("error").length, 0);
  const content = client.calls[0].params.messages[0].content;
  assert.deepEqual(
    content.map((b) => b.type),
    ["text", "image", "image", "text"],
  );
  assert.match(String(content[0].text), /^<session_snapshot>/);
  assert.deepEqual(content[1], { type: "image", source: { type: "base64", media_type: "image/png", data: PNG } });
  assert.deepEqual(content[2], { type: "image", source: { type: "base64", media_type: "image/jpeg", data: JPG } });
  assert.deepEqual(content[3], { type: "text", text: "이 화면 봐줘" });
  assert.ok(!JSON.stringify(content).includes("thumb"), "thumbnails never go to the API");

  // history replay: thumbnail or size only, never the image data
  const h = agent.history()[0];
  assert.equal(h.kind, "user");
  assert.deepEqual((h as { images?: unknown }).images, [
    { media_type: "image/png", bytes: PNG.length, thumb: THUMB },
    { media_type: "image/jpeg", bytes: JPG.length },
  ]);
  assert.ok(!JSON.stringify(agent.history()).includes(PNG));

  // logs: counts and sizes only
  const all = lines.join("\n");
  assert.match(all, /turn start: 7 chars, 2 images \d+ KiB b64/);
  assert.ok(!all.includes(PNG) && !all.includes(JPG.slice(0, 40)));
});

test("image-only message: no empty text block", async () => {
  const { client, agent } = setup();
  await agent.run("   ", [{ media_type: "image/png", data: PNG }]);
  assert.deepEqual(
    client.calls[0].params.messages[0].content.map((b) => b.type),
    ["text", "image"],
  );
});

test("text-only message is unchanged (same shape as before images existed)", async () => {
  const a = setup();
  const b = setup();
  await a.agent.run("템포 100");
  await b.agent.run("템포 100", []);
  for (const s of [a, b]) {
    const m = s.client.calls[0].params.messages;
    assert.deepEqual(m, [
      { role: "user", content: [{ type: "text", text: '<session_snapshot>\n{"tempo":120,"tracks":[]}\n</session_snapshot>' }, { type: "text", text: "템포 100" }] },
    ]);
    assert.deepEqual(s.agent.history()[0], { kind: "user", text: "템포 100" });
    assert.match(s.lines.join("\n"), /turn start: 6 chars, snapshot \d+ chars/);
  }
  assert.equal(JSON.stringify(a.client.calls[0].params), JSON.stringify(b.client.calls[0].params));
});

test("validation errors: type, count, size, base64; nothing is sent", async () => {
  const cases: Array<[Parameters<Agent["run"]>[1], RegExp]> = [
    [[{ media_type: "image/tiff", data: PNG }], /형식 image\/tiff/],
    [[{ media_type: "", data: PNG }], /형식 \(없음\)/],
    [Array.from({ length: 6 }, () => ({ media_type: "image/png", data: PNG })), /5장까지/],
    [[{ media_type: "image/png", data: "A".repeat(MAX_IMAGE_B64 + 4) }], /3\.5 MB/],
    [[{ media_type: "image/png", data: "not base64!!" }], /base64/],
    [[{ media_type: "image/png", data: "" }], /비어/],
  ];
  for (const [images, re] of cases) {
    const { client, agent, ui } = setup();
    await agent.run("hi", images);
    assert.equal(client.calls.length, 0, String(re));
    const errs = ui.ofType("error");
    assert.equal(errs.length, 1);
    assert.match(errs[0].message, re);
    assert.equal(agent.isBusy, false);
    assert.equal(agent.messages.length, 0);
  }
});

test("validateImages: bad thumbnails are dropped, image kept", () => {
  const r = validateImages([
    { media_type: "image/webp", data: PNG, thumb: "javascript:alert(1)" },
    { media_type: "image/gif", data: PNG, thumb: "data:image/png;base64," + "A".repeat(60 * 1024) },
  ]);
  assert.ok(r.ok);
  if (r.ok) {
    assert.deepEqual(r.history, [
      { media_type: "image/webp", bytes: PNG.length },
      { media_type: "image/gif", bytes: PNG.length },
    ]);
    assert.equal(r.blocks.length, 2);
  }
});
