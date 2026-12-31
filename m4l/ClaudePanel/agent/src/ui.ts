import { randomBytes, timingSafeEqual } from "node:crypto";
import http from "node:http";
import type { AddressInfo } from "node:net";
import { WebSocketServer, WebSocket } from "ws";
import { describeClipboard, MAX_CLIPBOARD_TEXT, type ClipboardContent } from "./clipboard";
import { errorMessage, nullLogger, type Logger } from "./log";

/** An image attached by the UI. Validated by the agent (agent.ts validateImages). */
export interface UiImage {
  media_type: string;
  data: string;
  /** Small data: URL made by the page, only kept for the history replay (never sent to the API). */
  thumb?: string;
}

/** Messages UI -> agent (docs/design/phase-5.md 4.6, 10.5, plus the clipboard bridge). */
export type UiMessage =
  | { type: "user"; text: string; images?: UiImage[]; mode?: "now" }
  | { type: "confirm"; id: string; ok: boolean }
  | { type: "abort" }
  | { type: "queue_now"; id: string }
  | { type: "queue_cancel"; id: string }
  | { type: "new" }
  | { type: "settings"; confirmAllWrites: boolean }
  | { type: "clipboard_read"; id: string }
  | { type: "clipboard_write"; text: string; id?: string }
  | { type: "key_set"; id: string; key: string }
  | { type: "key_clear"; id: string };

/** The part of clipboard.ts that HttpUi needs (tests inject a fake). */
export interface ClipboardLike {
  read(): Promise<ClipboardContent>;
  write(text: string): Promise<void>;
}

/** Longer key_set input is dropped; keys.ts checks the format of the rest. */
const MAX_KEY_INPUT = 1024;

/** 5 images x 3.5 MB base64 plus text and JSON overhead. */
export const MAX_PAYLOAD = 24 << 20;

function isId(v: unknown): v is string | number {
  return (typeof v === "string" && v.length <= 64) || (typeof v === "number" && Number.isFinite(v));
}

function parseImages(v: unknown): UiImage[] | null | undefined {
  if (v === undefined || v === null) return undefined;
  if (!Array.isArray(v)) return null;
  return v.map((x) => {
    const o = (x && typeof x === "object" ? x : {}) as Record<string, unknown>;
    const img: UiImage = {
      media_type: typeof o.media_type === "string" ? o.media_type : "",
      data: typeof o.data === "string" ? o.data : "",
    };
    if (typeof o.thumb === "string") img.thumb = o.thumb;
    return img;
  });
}

export function parseUiMessage(raw: string): UiMessage | null {
  let m: unknown;
  try {
    m = JSON.parse(raw);
  } catch {
    return null;
  }
  if (!m || typeof m !== "object") return null;
  const o = m as Record<string, unknown>;
  switch (o.type) {
    case "user": {
      if (typeof o.text !== "string") return null;
      const images = parseImages(o.images);
      if (images === null) return null;
      const m: Extract<UiMessage, { type: "user" }> = images && images.length ? { type: "user", text: o.text, images } : { type: "user", text: o.text };
      // "now" (sent while busy): interrupt the running turn. Anything else queues.
      if (o.mode === "now") m.mode = "now";
      return m;
    }
    case "queue_now":
    case "queue_cancel":
      return isId(o.id) ? { type: o.type, id: String(o.id) } : null;
    case "confirm":
      return typeof o.id === "string" || typeof o.id === "number" ? { type: "confirm", id: String(o.id), ok: o.ok === true } : null;
    case "abort":
      return { type: "abort" };
    case "new":
      return { type: "new" };
    case "settings":
      return { type: "settings", confirmAllWrites: o.confirmAllWrites === true };
    case "clipboard_read":
      return isId(o.id) ? { type: "clipboard_read", id: String(o.id) } : null;
    case "clipboard_write": {
      if (typeof o.text !== "string" || o.text.length > MAX_CLIPBOARD_TEXT) return null;
      return isId(o.id) ? { type: "clipboard_write", text: o.text, id: String(o.id) } : { type: "clipboard_write", text: o.text };
    }
    case "key_set":
      return isId(o.id) && typeof o.key === "string" && o.key.length <= MAX_KEY_INPUT ? { type: "key_set", id: String(o.id), key: o.key } : null;
    case "key_clear":
      return isId(o.id) ? { type: "key_clear", id: String(o.id) } : null;
    default:
      return null;
  }
}

export interface HttpUiOptions {
  html: string;
  nonce?: string;
  port?: number;
  log?: Logger;
  /** Answers clipboard_read / clipboard_write itself; without it those get an error reply. */
  clipboard?: ClipboardLike;
}

const HOST = "127.0.0.1";

function sameSecret(a: string, b: string): boolean {
  const x = Buffer.from(a);
  const y = Buffer.from(b);
  return x.length === y.length && timingSafeEqual(x, y);
}

/**
 * Serves the chat page and a WebSocket on one ephemeral 127.0.0.1 port. The WebSocket handshake
 * needs `?k=<nonce>` (the nonce only travels in the URL that node.script hands to jweb / the browser).
 */
export class HttpUi {
  readonly nonce: string;
  private readonly html: string;
  private readonly log: Logger;
  private readonly server: http.Server;
  private readonly wss: WebSocketServer;
  private port = 0;
  private messageHandler: (msg: UiMessage, ws: WebSocket) => void = () => {};
  private connectHandler: (ws: WebSocket) => void = () => {};

  constructor(private readonly opts: HttpUiOptions) {
    this.html = opts.html;
    this.nonce = opts.nonce ?? randomBytes(16).toString("hex");
    this.log = opts.log ?? nullLogger;
    this.server = http.createServer((req, res) => this.handleHttp(req, res));
    this.wss = new WebSocketServer({
      server: this.server,
      maxPayload: MAX_PAYLOAD,
      verifyClient: (info: { origin: string; req: http.IncomingMessage }) => this.verify(info.req, info.origin),
    });
    this.wss.on("connection", (ws) => this.handleConnection(ws));
  }

  get url(): string {
    return `http://${HOST}:${this.port}/?k=${this.nonce}`;
  }

  get boundPort(): number {
    return this.port;
  }

  start(): Promise<{ port: number; url: string }> {
    return new Promise((resolve, reject) => {
      const onError = (e: Error) => reject(e);
      this.server.once("error", onError);
      this.server.listen(this.opts.port ?? 0, HOST, () => {
        this.server.off("error", onError);
        this.port = (this.server.address() as AddressInfo).port;
        resolve({ port: this.port, url: this.url });
      });
    });
  }

  onMessage(handler: (msg: UiMessage, ws: WebSocket) => void): void {
    this.messageHandler = handler;
  }

  onConnect(handler: (ws: WebSocket) => void): void {
    this.connectHandler = handler;
  }

  send(ws: WebSocket, event: unknown): void {
    if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(event));
  }

  broadcast(event: unknown): void {
    const data = JSON.stringify(event);
    for (const ws of this.wss.clients) {
      if (ws.readyState === WebSocket.OPEN) ws.send(data);
    }
  }

  get clientCount(): number {
    return this.wss.clients.size;
  }

  close(): Promise<void> {
    for (const ws of this.wss.clients) ws.terminate();
    return new Promise((resolve) => {
      this.wss.close(() => this.server.close(() => resolve()));
      this.server.closeAllConnections?.();
    });
  }

  private allowedHost(host: string | undefined): boolean {
    return host === `${HOST}:${this.port}` || host === `localhost:${this.port}`;
  }

  private verify(req: http.IncomingMessage, origin: string | undefined): boolean {
    try {
      const u = new URL(req.url ?? "/", `http://${HOST}`);
      const k = u.searchParams.get("k") ?? "";
      if (!sameSecret(k, this.nonce)) return false;
      if (!this.allowedHost(req.headers.host)) return false;
      // Browsers always send Origin; it must be this page. Non-browser clients send none.
      if (origin && origin !== "null" && origin !== `http://${HOST}:${this.port}` && origin !== `http://localhost:${this.port}`) return false;
      return true;
    } catch {
      return false;
    }
  }

  private handleHttp(req: http.IncomingMessage, res: http.ServerResponse): void {
    if (!this.allowedHost(req.headers.host)) {
      res.writeHead(403, { "content-type": "text/plain" }).end("forbidden");
      return;
    }
    let u: URL;
    try {
      u = new URL(req.url ?? "/", `http://${HOST}`);
    } catch {
      res.writeHead(400, { "content-type": "text/plain" }).end("bad request"); // e.g. `GET //`
      return;
    }
    if (req.method === "GET" && (u.pathname === "/" || u.pathname === "/index.html")) {
      res.writeHead(200, {
        "content-type": "text/html; charset=utf-8",
        "cache-control": "no-store",
        "x-content-type-options": "nosniff",
        "referrer-policy": "no-referrer",
        "content-security-policy":
          `default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; ` +
          `connect-src ws://${HOST}:${this.port} ws://localhost:${this.port}; base-uri 'none'; form-action 'none'`,
      });
      res.end(this.html);
      return;
    }
    res.writeHead(404, { "content-type": "text/plain" }).end("not found");
  }

  private handleConnection(ws: WebSocket): void {
    this.log.info(`ui connected (${this.wss.clients.size} clients)`);
    ws.on("message", (data) => {
      const msg = parseUiMessage(data.toString());
      if (!msg) return;
      if (msg.type === "clipboard_read" || msg.type === "clipboard_write") {
        void this.handleClipboard(msg, ws);
        return;
      }
      try {
        this.messageHandler(msg, ws);
      } catch (e) {
        this.log.error(`ui message handler failed: ${errorMessage(e)}`);
      }
    });
    ws.on("error", (e) => this.log.error(`ui socket error: ${errorMessage(e)}`));
    try {
      this.connectHandler(ws);
    } catch (e) {
      this.log.error(`ui connect handler failed: ${errorMessage(e)}`);
    }
  }

  /** Clipboard bridge: replies only to the asking socket. Logs sizes, never content. */
  private async handleClipboard(msg: Extract<UiMessage, { type: "clipboard_read" | "clipboard_write" }>, ws: WebSocket): Promise<void> {
    const cb = this.opts.clipboard;
    if (msg.type === "clipboard_read") {
      if (!cb) return this.send(ws, { type: "clipboard", id: msg.id, error: "clipboard bridge unavailable" });
      try {
        const c = await cb.read();
        this.log.info(`clipboard_read: ${describeClipboard(c)}`);
        this.send(ws, { type: "clipboard", id: msg.id, ...c });
      } catch (e) {
        this.log.error(`clipboard_read failed: ${errorMessage(e)}`);
        this.send(ws, { type: "clipboard", id: msg.id, error: errorMessage(e) });
      }
      return;
    }
    try {
      if (!cb) throw new Error("clipboard bridge unavailable");
      await cb.write(msg.text);
      this.log.info(`clipboard_write: ${msg.text.length} chars`);
      if (msg.id !== undefined) this.send(ws, { type: "clipboard", id: msg.id, ok: true });
    } catch (e) {
      this.log.error(`clipboard_write failed: ${errorMessage(e)}`);
      if (msg.id !== undefined) this.send(ws, { type: "clipboard", id: msg.id, error: errorMessage(e) });
    }
  }
}
