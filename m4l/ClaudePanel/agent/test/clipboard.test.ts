import assert from "node:assert/strict";
import { test } from "node:test";
import { Clipboard, MAX_IMAGE_B64, parseClipboardInfo, describeClipboard, type ClipboardDeps, type ExecOptions } from "../src/clipboard";

interface Call {
  file: string;
  args: string[];
  opts?: ExecOptions;
}

type Responder = (file: string, args: string[], opts?: ExecOptions) => string | Error;

/** Fake exec + fake fs: records every call; `files` maps paths to contents for readFile. */
function fake(respond: Responder, files: Record<string, Buffer> = {}) {
  const calls: Call[] = [];
  const removed: string[] = [];
  const deps: Partial<ClipboardDeps> = {
    platform: "darwin",
    tmpdir: () => "/tmp/fake",
    mkdtemp: async (prefix) => `${prefix}XYZ`,
    readFile: async (p) => {
      const b = files[p];
      if (!b) throw new Error(`ENOENT ${p}`);
      return b;
    },
    rm: async (p) => {
      removed.push(p);
    },
    exec: async (file, args, opts) => {
      calls.push({ file, args, opts });
      const r = respond(file, args, opts);
      if (r instanceof Error) throw r;
      return r;
    },
  };
  return { calls, removed, cb: new Clipboard(deps) };
}

const DIR = "/tmp/fake/claude-panel-clip-XYZ";
const script = (c: Call) => c.args.filter((_, i) => i % 2 === 1).join("\n");

test("read: text only (no image flavour)", async () => {
  const { cb, calls, removed } = fake((file) => {
    if (file === "/usr/bin/pbpaste") return "템포 100\nline 2";
    if (file === "/usr/bin/osascript") return "«class utf8», 20, «class ut16», 42, string, 20, Unicode text, 40";
    return new Error(`unexpected ${file}`);
  });
  assert.deepEqual(await cb.read(), { text: "템포 100\nline 2" });
  assert.deepEqual(calls.map((c) => c.file).sort(), ["/usr/bin/osascript", "/usr/bin/pbpaste"]);
  assert.deepEqual(calls.find((c) => c.file === "/usr/bin/osascript")!.args, ["-e", "clipboard info"]);
  assert.equal(removed.length, 0, "no temp dir for text");
});

test("read: PNG flavour -> osascript writes PNGf, sips downscales to 1568 keeping aspect, temp dir removed", async () => {
  const png = Buffer.from("fake-png-bytes");
  const { cb, calls, removed } = fake(
    (file, args) => {
      if (file === "/usr/bin/pbpaste") return "";
      if (file === "/usr/bin/osascript") {
        if (args[1] === "clipboard info") return "«class PNGf», 81234, «class 8BPS», 99, TIFF picture, 300000";
        return ""; // the write script
      }
      if (file === "/usr/bin/sips") {
        if (args[0] === "-g") return args.at(-1) === `${DIR}/clip.png` ? "  pixelWidth: 3136\n  pixelHeight: 1960\n" : "  pixelWidth: 1568\n  pixelHeight: 980\n";
        return "";
      }
      return new Error(`unexpected ${file}`);
    },
    { [`${DIR}/out.png`]: png },
  );
  const out = await cb.read();
  assert.equal(out.text, undefined, "empty pbpaste -> no text");
  assert.deepEqual(out.image, { media_type: "image/png", data: png.toString("base64"), width: 1568, height: 980 });

  const write = calls.find((c) => c.file === "/usr/bin/osascript" && c.args[1] !== "clipboard info")!;
  assert.match(script(write), /open for access \(POSIX file "\/tmp\/fake\/claude-panel-clip-XYZ\/clip\.png"\) with write permission/);
  assert.match(script(write), /write \(the clipboard as «class PNGf»\) to f/);
  assert.match(script(write), /close access f/);
  const convert = calls.find((c) => c.file === "/usr/bin/sips" && c.args[0] === "-s")!;
  assert.deepEqual(convert.args, ["-s", "format", "png", "-Z", "1568", `${DIR}/clip.png`, "--out", `${DIR}/out.png`]);
  assert.deepEqual(removed, [DIR]);
});

test("read: small TIFF-only image is converted, never upscaled", async () => {
  const png = Buffer.from("small");
  const { cb, calls } = fake(
    (file, args) => {
      if (file === "/usr/bin/pbpaste") return "";
      if (file === "/usr/bin/osascript") return args[1] === "clipboard info" ? "TIFF picture, 5000" : "";
      if (file === "/usr/bin/sips") return args[0] === "-g" ? "pixelWidth: 200\npixelHeight: 100" : "";
      return new Error("unexpected");
    },
    { [`${DIR}/out.png`]: png },
  );
  const out = await cb.read();
  assert.deepEqual(out.image, { media_type: "image/png", data: png.toString("base64"), width: 200, height: 100 });
  const write = calls.find((c) => c.file === "/usr/bin/osascript" && c.args[1] !== "clipboard info")!;
  assert.match(script(write), /«class TIFF»/);
  assert.match(script(write), /clip\.tiff/);
  const convert = calls.find((c) => c.file === "/usr/bin/sips" && c.args[0] === "-s")!;
  assert.ok(!convert.args.includes("-Z"), "no -Z for an image already within 1568 px");
});

test("read: PNG still too large -> JPEG re-encode", async () => {
  const big = Buffer.alloc(Math.ceil((MAX_IMAGE_B64 / 4) * 3) + 30, 1);
  const jpg = Buffer.from("jpeg");
  const { cb, calls } = fake(
    (file, args) => {
      if (file === "/usr/bin/pbpaste") return "";
      if (file === "/usr/bin/osascript") return args[1] === "clipboard info" ? "«class PNGf», 9000000" : "";
      if (file === "/usr/bin/sips") return args[0] === "-g" ? "pixelWidth: 1500\npixelHeight: 1000" : "";
      return new Error("unexpected");
    },
    { [`${DIR}/out.png`]: big, [`${DIR}/out.jpg`]: jpg },
  );
  const out = await cb.read();
  assert.equal(out.image?.media_type, "image/jpeg");
  assert.equal(out.image?.data, jpg.toString("base64"));
  assert.ok(calls.some((c) => c.file === "/usr/bin/sips" && c.args.includes("jpeg")));
});

test("read: copied image file in Finder is read from its path", async () => {
  const png = Buffer.from("from-file");
  const { cb, calls } = fake(
    (file, args) => {
      if (file === "/usr/bin/pbpaste") return "shot.png";
      if (file === "/usr/bin/osascript") {
        if (args[1] === "clipboard info") return "«class furl», 40, Unicode text, 16, «class icns», 9000";
        if (/furl/.test(args[1])) return "/Users/me/Desktop/shot.png\n";
        return new Error("should not write the clipboard image");
      }
      if (file === "/usr/bin/sips") return args[0] === "-g" ? "pixelWidth: 800\npixelHeight: 600" : "";
      return new Error("unexpected");
    },
    { [`${DIR}/out.png`]: png },
  );
  const out = await cb.read();
  assert.equal(out.text, "shot.png");
  assert.equal(out.image?.data, png.toString("base64"));
  const convert = calls.find((c) => c.file === "/usr/bin/sips" && c.args[0] === "-s")!;
  assert.equal(convert.args.at(-3), "/Users/me/Desktop/shot.png");
});

test("read: errors", async () => {
  // osascript `clipboard info` failing (empty clipboard) is not an error by itself
  const empty = fake((file) => (file === "/usr/bin/pbpaste" ? "" : new Error("osascript failed")));
  assert.deepEqual(await empty.cb.read(), {});

  // sips failing while there is no text -> the error surfaces
  const broken = fake((file, args) => {
    if (file === "/usr/bin/pbpaste") return "";
    if (file === "/usr/bin/osascript") return args[1] === "clipboard info" ? "«class PNGf», 10" : "";
    return new Error("sips failed: Error 13");
  });
  await assert.rejects(broken.cb.read(), /sips failed/);
  assert.deepEqual(broken.removed, [DIR], "temp dir removed on failure too");

  // ...but with text present the text still comes back
  const partial = fake((file, args) => {
    if (file === "/usr/bin/pbpaste") return "hello";
    if (file === "/usr/bin/osascript") return args[1] === "clipboard info" ? "«class PNGf», 10" : "";
    return new Error("sips failed");
  });
  assert.deepEqual(await partial.cb.read(), { text: "hello" });

  const notMac = new Clipboard({ platform: "linux" });
  await assert.rejects(notMac.read(), /macOS only/);
  await assert.rejects(notMac.write("x"), /macOS only/);
});

test("write: pbcopy gets the text on stdin", async () => {
  const { cb, calls } = fake(() => "");
  await cb.write("복사할 텍스트\n둘째 줄");
  assert.equal(calls.length, 1);
  assert.equal(calls[0].file, "/usr/bin/pbcopy");
  assert.deepEqual(calls[0].args, []);
  assert.equal(calls[0].opts?.input, "복사할 텍스트\n둘째 줄");

  const failing = fake(() => new Error("pbcopy failed"));
  await assert.rejects(failing.cb.write("x"), /pbcopy failed/);
});

test("parseClipboardInfo and describeClipboard (no content in the log line)", () => {
  assert.deepEqual(parseClipboardInfo("«class PNGf», 1, TIFF picture, 2"), { png: true, tiff: true, file: false });
  assert.deepEqual(parseClipboardInfo("Unicode text, 4"), { png: false, tiff: false, file: false });
  const line = describeClipboard({ text: "secret words", image: { media_type: "image/png", data: "QUJD", width: 10, height: 5 } });
  assert.equal(line, "text 12 chars, image image/png 10x5 0 KiB b64");
  assert.ok(!line.includes("secret"));
});
