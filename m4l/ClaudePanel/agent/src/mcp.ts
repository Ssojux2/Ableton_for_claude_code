import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport, StreamableHTTPError } from "@modelcontextprotocol/sdk/client/streamableHttp.js";
import { McpError } from "@modelcontextprotocol/sdk/types.js";
import type { McpLike, ToolCallResult } from "./agent";
import { errorMessage, nullLogger, type Logger } from "./log";
import type { ToolInfo } from "./tools";

export interface McpConnectInfo {
  tools: ToolInfo[];
  instructions: string;
}

export interface McpBridgeOptions {
  url: string;
  /** Read on every (re)connect, so a re-run of install.sh is picked up. */
  token: () => string;
  /** Called before a reconnect (ensureMcpServer). */
  ensure?: () => Promise<unknown>;
  log?: Logger;
}

type ContentItem = { type: string; text?: string; [k: string]: unknown };

export function resultText(result: { content?: unknown; structuredContent?: unknown; isError?: boolean }): ToolCallResult {
  const parts: string[] = [];
  const content = Array.isArray(result.content) ? (result.content as ContentItem[]) : [];
  for (const c of content) {
    if (c.type === "text" && typeof c.text === "string") parts.push(c.text);
    else parts.push(JSON.stringify(c));
  }
  if (!parts.length && result.structuredContent !== undefined) parts.push(JSON.stringify(result.structuredContent));
  return { text: parts.join("\n"), isError: result.isError === true };
}

/** The request provably did not run: nothing listened on the port, the session was unknown, or it was never sent. */
function neverRan(e: unknown): boolean {
  if (e instanceof StreamableHTTPError) return e.code === 404; // session gone (server restarted)
  if ((e as { cause?: { code?: unknown } })?.cause?.code === "ECONNREFUSED") return true;
  return e instanceof Error && e.message === "Not connected"; // the SDK client was already closed
}

/** The server answered with an error (or the call timed out): the connection is fine, nothing to retry. */
function wasAnswered(e: unknown): boolean {
  return e instanceof McpError || (e instanceof StreamableHTTPError && e.code !== undefined && e.code >= 400 && e.code < 500);
}

interface Connection {
  client: Client;
  info: McpConnectInfo;
  /** Calls in flight. A replaced connection is closed when the last one settles, so they are not cut off. */
  calls: number;
}

/** MCP client over streamable HTTP with `Authorization: Bearer <token>` on every request. */
export class McpBridge implements McpLike {
  private conn: Connection | null = null;
  /** The connect in progress, shared by every caller that needs a connection. */
  private connecting: Promise<Connection> | null = null;
  private readonly log: Logger;

  constructor(private readonly opts: McpBridgeOptions) {
    this.log = opts.log ?? nullLogger;
  }

  get connected(): boolean {
    return this.conn !== null;
  }

  async connect(): Promise<McpConnectInfo> {
    return (await this.open(false)).info;
  }

  private open(ensure: boolean): Promise<Connection> {
    this.connecting ??= this.openNew(ensure).finally(() => {
      this.connecting = null;
    });
    return this.connecting;
  }

  private async openNew(ensure: boolean): Promise<Connection> {
    this.drop(this.conn);
    if (ensure) await this.opts.ensure?.();
    const transport = new StreamableHTTPClientTransport(new URL(this.opts.url), {
      requestInit: { headers: { Authorization: `Bearer ${this.opts.token()}` } },
    });
    const client = new Client({ name: "claude-panel", version: "0.1.0" });
    try {
      await client.connect(transport);
      const listed = await client.listTools();
      const tools: ToolInfo[] = listed.tools
        .map((t) => ({
          name: t.name,
          description: t.description,
          inputSchema: t.inputSchema as Record<string, unknown>,
          annotations: (t.annotations ?? null) as ToolInfo["annotations"],
        }))
        .sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
      this.conn = { client, info: { tools, instructions: client.getInstructions() ?? "" }, calls: 0 };
      this.log.info(`mcp connected: ${tools.length} tools`);
      return this.conn;
    } catch (e) {
      await closeClient(client);
      throw e;
    }
  }

  /** Stops using `conn` (the next call reconnects). No-op when another call already replaced it. */
  private drop(conn: Connection | null): void {
    if (!conn || this.conn !== conn) return;
    this.conn = null;
    if (conn.calls === 0) void closeClient(conn.client);
  }

  /**
   * Reconnects and sends the call again (once) only if that cannot apply a change twice: the request never ran,
   * or the tool is read-only. Otherwise the caller (the model) is told that the change may have been applied.
   */
  async callTool(name: string, args: Record<string, unknown>, timeoutMs = 60000, signal?: AbortSignal): Promise<ToolCallResult> {
    for (let attempt = 0; ; attempt++) {
      const conn = this.conn ?? (await this.open(true));
      conn.calls++;
      try {
        const r = await conn.client.callTool({ name, arguments: args }, undefined, { timeout: timeoutMs, signal });
        return resultText(r as { content?: unknown; structuredContent?: unknown; isError?: boolean });
      } catch (e) {
        const unsent = neverRan(e);
        if (signal?.aborted || (!unsent && wasAnswered(e))) throw e;
        this.drop(conn);
        const safe = unsent || conn.info.tools.some((t) => t.name === name && t.annotations?.readOnlyHint === true);
        this.log.error(`mcp call ${name} failed (${errorMessage(e)}); ${!safe ? "not sent again" : attempt === 0 ? "reconnecting once" : "giving up"}`);
        if (!safe) {
          throw new Error(
            `the connection was lost before ${name} answered (${errorMessage(e)}). The change may already have been applied. ` +
              "Re-read the state (get_session_overview, get_track, ...) before you try it again.",
          );
        }
        if (attempt > 0) throw e;
      } finally {
        conn.calls--;
        if (conn.calls === 0 && this.conn !== conn) void closeClient(conn.client);
      }
    }
  }

  async close(): Promise<void> {
    const c = this.conn;
    this.conn = null;
    if (c) await closeClient(c.client);
  }
}

async function closeClient(client: Client): Promise<void> {
  try {
    await client.close();
  } catch {
    /* ignore */
  }
}
