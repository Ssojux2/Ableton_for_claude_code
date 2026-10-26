// Clipboard bridge through node: inside Live the jweb (CEF) page often never sees Cmd+V/C/X and has no
// async Clipboard API, so the page asks node for the macOS clipboard instead (pbpaste / osascript / sips,
// and pbcopy for writing). Every external command goes through an injected `exec` so tests can fake it.
import { execFile } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import os from "node:os";
import { extname, join } from "node:path";

export const MAX_IMAGE_SIDE = 1568;
/** Base64 length limit for one image (agent.ts enforces the same number). */
export const MAX_IMAGE_B64 = Math.floor(3.5 * 1024 * 1024);
export const MAX_CLIPBOARD_TEXT = 1_000_000;

export interface ClipboardImage {
  media_type: "image/png" | "image/jpeg";
  data: string;
  width?: number;
  height?: number;
}

export interface ClipboardContent {
  text?: string;
  image?: ClipboardImage;
}

export interface ExecOptions {
  /** Written to the child's stdin (pbcopy). */
  input?: string;
  timeoutMs?: number;
}

/** Runs a program (no shell) and resolves with its stdout as UTF-8. Rejects on a non-zero exit. */
export type ExecFn = (file: string, args: string[], opts?: ExecOptions) => Promise<string>;

export interface ClipboardDeps {
  exec: ExecFn;
  mkdtemp(prefix: string): Promise<string>;
  readFile(path: string): Promise<Buffer>;
  rm(path: string): Promise<void>;
  tmpdir(): string;
  platform: string;
}

/** pbcopy/pbpaste pick the text encoding from the locale; node.script may inherit none. */
const UTF8_ENV = { LANG: "en_US.UTF-8", LC_ALL: "en_US.UTF-8", LC_CTYPE: "UTF-8" };

export const defaultExec: ExecFn = (file, args, opts = {}) =>
  new Promise((resolve, reject) => {
    const child = execFile(
      file,
      args,
      { encoding: "utf8", timeout: opts.timeoutMs ?? 10_000, maxBuffer: 64 << 20, env: { ...process.env, ...UTF8_ENV } },
      (err, stdout, stderr) => {
        if (err) {
          const detail = String(stderr || "").trim().split("\n")[0];
          reject(new Error(`${file.split("/").pop()} failed${detail ? `: ${detail}` : `: ${err.message}`}`));
        } else {
          resolve(String(stdout));
        }
      },
    );
    if (opts.input !== undefined) child.stdin?.end(opts.input, "utf8");
    else child.stdin?.end();
  });

export const defaultClipboardDeps: ClipboardDeps = {
  exec: defaultExec,
  mkdtemp: (prefix) => mkdtemp(prefix),
  readFile: (p) => readFile(p),
  rm: (p) => rm(p, { recursive: true, force: true }),
  tmpdir: () => os.tmpdir(),
  platform: process.platform,
};

const PBPASTE = "/usr/bin/pbpaste";
const PBCOPY = "/usr/bin/pbcopy";
const OSASCRIPT = "/usr/bin/osascript";
const SIPS = "/usr/bin/sips";

const IMAGE_FILE_EXT = new Set([".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".tif", ".tiff", ".bmp"]);

/** AppleScript string literal. */
function asString(s: string): string {
  return `"${s.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
}

function osa(lines: string[]): string[] {
  return lines.flatMap((l) => ["-e", l]);
}

/** Which image flavours `clipboard info` lists (`«class PNGf», 123, TIFF picture, 456, «class furl», 40 ...`). */
export function parseClipboardInfo(info: string): { png: boolean; tiff: boolean; file: boolean } {
  return {
    png: /PNGf/.test(info),
    tiff: /TIFF picture|class TIFF/.test(info),
    file: /class furl/.test(info),
  };
}

function parseDims(out: string): { width?: number; height?: number } {
  const w = /pixelWidth:\s*(\d+)/.exec(out);
  const h = /pixelHeight:\s*(\d+)/.exec(out);
  return { width: w ? Number(w[1]) : undefined, height: h ? Number(h[1]) : undefined };
}

export class Clipboard {
  private readonly d: ClipboardDeps;

  constructor(deps: Partial<ClipboardDeps> = {}) {
    this.d = { ...defaultClipboardDeps, ...deps };
  }

  private ensureMac(): void {
    if (this.d.platform !== "darwin") throw new Error("clipboard bridge is macOS only");
  }

  /** Text (pbpaste) and/or an image (PNG/TIFF flavour, or a copied image file), downscaled to 1568 px. */
  async read(): Promise<ClipboardContent> {
    this.ensureMac();
    const out: ClipboardContent = {};
    const [text, image] = await Promise.allSettled([this.d.exec(PBPASTE, [], { timeoutMs: 5000 }), this.readImage()]);
    if (text.status === "fulfilled" && text.value) {
      out.text = text.value.length > MAX_CLIPBOARD_TEXT ? text.value.slice(0, MAX_CLIPBOARD_TEXT) : text.value;
    }
    if (image.status === "fulfilled" && image.value) out.image = image.value;
    // One half failing is fine when the other produced something.
    if (!out.text && !out.image) {
      if (image.status === "rejected") throw image.reason;
      if (text.status === "rejected") throw text.reason;
    }
    return out;
  }

  async write(text: string): Promise<void> {
    this.ensureMac();
    await this.d.exec(PBCOPY, [], { input: String(text), timeoutMs: 5000 });
  }

  private async readImage(): Promise<ClipboardImage | undefined> {
    let info: string;
    try {
      info = await this.d.exec(OSASCRIPT, osa(["clipboard info"]), { timeoutMs: 5000 });
    } catch {
      return undefined; // an empty clipboard makes `clipboard info` fail on some systems
    }
    const has = parseClipboardInfo(info);
    if (!has.png && !has.tiff && !has.file) return undefined;

    const dir = await this.d.mkdtemp(join(this.d.tmpdir(), "claude-panel-clip-"));
    try {
      let src: string | null = null;
      if (has.file) src = await this.copiedImageFile();
      if (!src && (has.png || has.tiff)) {
        const kind = has.png ? "PNGf" : "TIFF";
        src = join(dir, has.png ? "clip.png" : "clip.tiff");
        await this.d.exec(
          OSASCRIPT,
          osa([
            `set f to open for access (POSIX file ${asString(src)}) with write permission`,
            "try",
            "set eof f to 0",
            `write (the clipboard as «class ${kind}») to f`,
            "close access f",
            "on error m",
            "close access f",
            "error m",
            "end try",
          ]),
          { timeoutMs: 10_000 },
        );
      }
      if (!src) return undefined;
      return await this.toPng(src, dir);
    } finally {
      await this.d.rm(dir).catch(() => undefined);
    }
  }

  /** A file copied in Finder: its POSIX path when it looks like an image, else null. */
  private async copiedImageFile(): Promise<string | null> {
    try {
      const p = (await this.d.exec(OSASCRIPT, osa(["POSIX path of (the clipboard as «class furl»)"]), { timeoutMs: 5000 })).trim();
      return p && IMAGE_FILE_EXT.has(extname(p).toLowerCase()) ? p : null;
    } catch {
      return null;
    }
  }

  private async dims(path: string): Promise<{ width?: number; height?: number }> {
    return parseDims(await this.d.exec(SIPS, ["-g", "pixelWidth", "-g", "pixelHeight", path], { timeoutMs: 10_000 }));
  }

  /** PNG at most 1568 px on the long side (sips -Z also upscales, so only shrink). JPEG if the PNG is too big. */
  private async toPng(src: string, dir: string): Promise<ClipboardImage> {
    const before = await this.dims(src);
    const long = Math.max(before.width ?? 0, before.height ?? 0);
    const out = join(dir, "out.png");
    const resize = long > MAX_IMAGE_SIDE ? ["-Z", String(MAX_IMAGE_SIDE)] : [];
    await this.d.exec(SIPS, ["-s", "format", "png", ...resize, src, "--out", out], { timeoutMs: 20_000 });
    let size = resize.length ? await this.dims(out) : before;
    let media_type: ClipboardImage["media_type"] = "image/png";
    let data = (await this.d.readFile(out)).toString("base64");
    if (data.length > MAX_IMAGE_B64) {
      // A photo-like screenshot: PNG stays large even at 1568 px.
      const jpg = join(dir, "out.jpg");
      await this.d.exec(SIPS, ["-s", "format", "jpeg", "-s", "formatOptions", "85", out, "--out", jpg], { timeoutMs: 20_000 });
      data = (await this.d.readFile(jpg)).toString("base64");
      media_type = "image/jpeg";
      size = size.width ? size : await this.dims(jpg);
    }
    const img: ClipboardImage = { media_type, data };
    if (size.width) img.width = size.width;
    if (size.height) img.height = size.height;
    return img;
  }
}

/** One line for the log: sizes only, never content. */
export function describeClipboard(c: ClipboardContent): string {
  const t = c.text ? `text ${c.text.length} chars` : "no text";
  const i = c.image ? `image ${c.image.media_type} ${c.image.width ?? "?"}x${c.image.height ?? "?"} ${Math.round(c.image.data.length / 1024)} KiB b64` : "no image";
  return `${t}, ${i}`;
}
