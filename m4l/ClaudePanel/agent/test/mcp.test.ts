import assert from "node:assert/strict";
import http from "node:http";
import type { AddressInfo } from "node:net";
import { test } from "node:test";
import { Agent } from "../src/agent";
import { McpBridge, type McpBridgeOptions } from "../src/mcp";
import { assertHistoryValid, CFG, FakeClient, FakeUi, msg, text, toolUse, TOOLS } from "./helpers";

type Reply = "ok" | "drop" | "truncate" | "500" | Promise<unknown>;
type Rpc = { id?: number; method: string; params?: { protocolVersion?: string; name?: string; arguments?: Record<string, unknown> } };

/** Streamable HTTP MCP server (JSON responses, sessions, like mcp_server --http) on an ephemeral port. */
class FakeMcpServer {
  readonly executed: string[] = [];
  initialized = 0;
  /** What happens after a tool ran: answer, drop the socket, cut the body short, fail with HTTP 500, or answer once a promise settles. */
  reply: (name: string) => Reply = () => "ok";
  /** Awaited before a 404 for an unknown session is sent. */
  before404: (name: string) => Promise<unknown> | void = () => {};
  port = 0;
  private sessions = new Set<string>();
  private server: http.Server | null = null;

  get url(): string {
    return `http://127.0.0.1:${this.port}/mcp`;
  }

  async start(): Promise<void> {
    this.server = http.createServer((req, res) => void this.handle(req, res));
    await new Promise<void>((r) => this.server!.listen(this.port, "127.0.0.1", r));
    this.port = (this.server.address() as AddressInfo).port;
  }

  async stop(): Promise<void> {
    const s = this.server;
    this.server = null;
    this.expireSessions();
    if (!s) return;
    const closed = new Promise((r) => s.close(r));
    s.closeAllConnections();
    await closed;
  }

  expireSessions(): void {
    this.sessions.clear();
  }

  private async handle(req: http.IncomingMessage, res: http.ServerResponse): Promise<void> {
    if (req.method !== "POST") return void res.writeHead(405).end();
    let raw = "";
    for await (const chunk of req) raw += chunk;
    const rpc = JSON.parse(raw) as Rpc;
    const json = (result: unknown, headers = {}) =>
      res.writeHead(200, { "content-type": "application/json", ...headers }).end(JSON.stringify({ jsonrpc: "2.0", id: rpc.id, result }));

    if (rpc.method === "initialize") {
      const id = `s${++this.initialized}`;
      this.sessions.add(id);
      return void json({ protocolVersion: rpc.params!.protocolVersion, capabilities: { tools: {} }, serverInfo: { name: "fake", version: "0" } }, { "mcp-session-id": id });
    }
    const name = rpc.params?.name ?? "";
    if (!this.sessions.has(String(req.headers["mcp-session-id"]))) {
      await this.before404(name);
      return void res.writeHead(404).end("Session not found");
    }
    if (rpc.id === undefined) return void res.writeHead(202).end();
    if (rpc.method === "tools/list") return void json({ tools: TOOLS });

    this.executed.push(name);
    const reply = this.reply(name);
    if (reply === "drop") return void req.socket.destroy();
    if (reply === "500") return void res.writeHead(500).end("Internal Server Error");
    if (reply === "truncate") {
      res.writeHead(200, { "content-type": "application/json", "content-length": "500" });
      res.write('{"jsonrpc":');
      return void setTimeout(() => req.socket.destroy(), 20);
    }
    if (reply !== "ok") await reply;
    json({ content: [{ type: "text", text: `${name} done` }] });
  }
}

async function withBridge(fn: (server: FakeMcpServer, bridge: McpBridge) => Promise<void>, ensure?: (server: FakeMcpServer) => McpBridgeOptions["ensure"]): Promise<void> {
  const server = new FakeMcpServer();
  await server.start();
  const bridge = new McpBridge({ url: server.url, token: () => "t", ensure: ensure?.(server) });
  try {
    await fn(server, bridge);
  } finally {
    await bridge.close();
    await server.stop();
  }
}

function gate(): { open: () => void; opened: Promise<void> } {
  let open!: () => void;
  const opened = new Promise<void>((r) => (open = r));
  return { open, opened };
}

for (const how of ["drop", "truncate", "500"] as const) {
  test(`connection lost after a write ran (${how}): not sent again, the error says it may have been applied, the next call works`, async () => {
    await withBridge(async (server, bridge) => {
      await bridge.connect();
      server.reply = () => how;
      await assert.rejects(bridge.callTool("delete_track", { track: 2 }), /delete_track.*may already have been applied.*[Rr]e-read/s);
      assert.deepEqual(server.executed, ["delete_track"]);
      server.reply = () => "ok";
      assert.deepEqual(await bridge.callTool("set_track", { track: 0 }), { text: "set_track done", isError: false });
      assert.deepEqual(server.executed, ["delete_track", "set_track"]);
    });
  });

  test(`connection lost during a read-only tool (${how}): retried once`, async () => {
    await withBridge(async (server, bridge) => {
      await bridge.connect();
      server.reply = () => (server.executed.length === 1 ? how : "ok");
      assert.equal((await bridge.callTool("get_track", { track: 0 })).text, "get_track done");
      assert.deepEqual(server.executed, ["get_track", "get_track"]);
    });
  });
}

test("a read-only tool that keeps failing is tried twice, without the 'may have been applied' text", async () => {
  await withBridge(async (server, bridge) => {
    server.reply = () => "drop";
    await assert.rejects(bridge.callTool("get_track", {}), (e: Error) => !/applied/.test(e.message));
    assert.equal(server.executed.length, 2);
  });
});

test("session gone (404): a write is sent again on a new session and runs once", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    server.expireSessions();
    assert.equal((await bridge.callTool("delete_track", { track: 2 })).text, "delete_track done");
    assert.deepEqual(server.executed, ["delete_track"]);
    assert.equal(server.initialized, 2);
  });
});

test("404, then the connection drops during the retry: still only one execution, and the caller is told", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    server.expireSessions();
    server.reply = () => "drop";
    await assert.rejects(bridge.callTool("delete_track", { track: 2 }), /may already have been applied/);
    assert.deepEqual(server.executed, ["delete_track"]);
  });
});

test("connection refused: ensure() brings the server back and the write runs once", async () => {
  await withBridge(
    async (server, bridge) => {
      await bridge.connect();
      await server.stop();
      // Until fetch has noticed that its idle sockets are closed, a request on one is "lost", not "refused".
      const refused = () => fetch(server.url).then(() => false, (e) => e.cause?.code === "ECONNREFUSED");
      while (!(await refused())) await new Promise((r) => setTimeout(r, 5));
      assert.equal((await bridge.callTool("delete_track", { track: 2 })).text, "delete_track done");
      assert.deepEqual(server.executed, ["delete_track"]);
    },
    (server) => () => server.start(),
  );
});

test("parallel calls, second 404 while the first call's retry is running: both succeed on one new session", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    server.expireSessions();
    const firstRetried = gate();
    const secondRan = gate();
    server.before404 = (name) => (name === "set_session_state" ? firstRetried.opened : undefined);
    server.reply = (name) => {
      if (name === "set_session_state") return secondRan.open(), "ok";
      firstRetried.open();
      return secondRan.opened; // the first retry stays in flight until the second call got through
    };
    const [a, b] = await Promise.all([bridge.callTool("set_track", {}), bridge.callTool("set_session_state", {})]);
    assert.deepEqual([a.text, b.text], ["set_track done", "set_session_state done"]);
    assert.deepEqual(server.executed, ["set_track", "set_session_state"]);
    assert.equal(server.initialized, 2, "one shared reconnect");
  });
});

test("parallel calls, second 404 after the first call has finished: both succeed", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    server.expireSessions();
    const firstDone = gate();
    server.before404 = (name) => (name === "set_session_state" ? firstDone.opened : undefined);
    const second = bridge.callTool("set_session_state", {});
    second.catch(() => undefined);
    await bridge.callTool("set_track", {});
    firstDone.open();
    assert.equal((await second).text, "set_session_state done");
    assert.deepEqual(server.executed, ["set_track", "set_session_state"]);
    assert.equal(server.initialized, 2);
  });
});

test("a call still running on the old connection survives another call's reconnect", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    const slow = gate();
    server.reply = (name) => (name === "set_track" ? slow.opened : server.executed.length === 2 ? "drop" : "ok");
    const running = bridge.callTool("set_track", {});
    running.catch(() => undefined);
    while (!server.executed.length) await new Promise((r) => setTimeout(r, 5));
    assert.equal((await bridge.callTool("get_track", {})).text, "get_track done");
    slow.open();
    assert.equal((await running).text, "set_track done");
    assert.deepEqual(server.executed, ["set_track", "get_track", "get_track"]);
  });
});

test("parallel first calls share one connection", async () => {
  await withBridge(async (server, bridge) => {
    await Promise.all([bridge.callTool("get_track", {}), bridge.callTool("set_track", {}), bridge.connect()]);
    assert.equal(server.initialized, 1);
    assert.equal(bridge.connected, true);
  });
});

test("the model sees the 'may have been applied' error as the tool_result", async () => {
  await withBridge(async (server, bridge) => {
    await bridge.connect();
    server.reply = (name) => (name === "set_track" ? "drop" : "ok");
    const client = new FakeClient([msg([toolUse("t1", "set_track", { track: 0 })], "tool_use"), msg([text("ok")], "end_turn")]);
    const agent = new Agent({ client, mcp: bridge, ui: new FakeUi(), cfg: CFG, tools: TOOLS });
    await agent.run("x");
    const result = client.calls[1].params.messages[2].content[0];
    assert.equal(result.is_error, true);
    assert.match(String(result.content), /may already have been applied/);
    assertHistoryValid(client, agent);
  });
});
