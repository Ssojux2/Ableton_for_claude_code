import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";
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

/** Errors where the request most likely never reached the server: safe to reconnect and retry once. */
function isConnectionError(e: unknown): boolean {
  const code = (e as { code?: unknown })?.code;
  if (code === 404) return true; // session gone (server restarted)
  const msg = `${errorMessage(e)} ${String((e as { cause?: unknown })?.cause ?? "")}`;
  return /ECONNREFUSED|ECONNRESET|fetch failed|Not connected|socket hang up|terminated|session/i.test(msg);
}

/** MCP client over streamable HTTP with `Authorization: Bearer <token>` on every request. */
export class McpBridge implements McpLike {
  private client: Client | null = null;
  private transport: StreamableHTTPClientTransport | null = null;
  private readonly log: Logger;
  private info: McpConnectInfo | null = null;

  constructor(private readonly opts: McpBridgeOptions) {
    this.log = opts.log ?? nullLogger;
  }

  get connected(): boolean {
    return this.client !== null;
  }

  async connect(): Promise<McpConnectInfo> {
    await this.close();
    const transport = new StreamableHTTPClientTransport(new URL(this.opts.url), {
      requestInit: { headers: { Authorization: `Bearer ${this.opts.token()}` } },
    });
    const client = new Client({ name: "claude-panel", version: "0.1.0" });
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
    this.client = client;
    this.transport = transport;
    this.info = { tools, instructions: client.getInstructions() ?? "" };
    this.log.info(`mcp connected: ${tools.length} tools`);
    return this.info;
  }

  async callTool(name: string, args: Record<string, unknown>, timeoutMs = 60000, signal?: AbortSignal): Promise<ToolCallResult> {
    try {
      return await this.callOnce(name, args, timeoutMs, signal);
    } catch (e) {
      if (signal?.aborted || !isConnectionError(e)) throw e;
      this.log.error(`mcp call ${name} failed (${errorMessage(e)}); reconnecting once`);
      await this.opts.ensure?.();
      await this.connect();
      return this.callOnce(name, args, timeoutMs, signal);
    }
  }

  private async callOnce(name: string, args: Record<string, unknown>, timeoutMs: number, signal?: AbortSignal): Promise<ToolCallResult> {
    if (!this.client) {
      await this.opts.ensure?.();
      await this.connect();
    }
    const r = await this.client!.callTool({ name, arguments: args }, undefined, { timeout: timeoutMs, signal });
    return resultText(r as { content?: unknown; structuredContent?: unknown; isError?: boolean });
  }

  async close(): Promise<void> {
    const c = this.client;
    this.client = null;
    this.transport = null;
    if (c) {
      try {
        await c.close();
      } catch {
        /* ignore */
      }
    }
  }
}
