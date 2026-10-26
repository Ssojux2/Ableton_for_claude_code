import { strict as assert } from "node:assert";
import { createServer, type Server } from "node:http";
import { test } from "node:test";
import { checkHealth, healthProof } from "../src/serverLauncher";

const TOKEN = "t0ken-for-tests";

function serve(handler: (url: URL, auth: string | undefined) => { status: number; body: unknown }): Promise<{ port: number; server: Server; seenAuth: string[] }> {
  const seenAuth: string[] = [];
  const server = createServer((req, res) => {
    const auth = req.headers.authorization;
    if (auth) seenAuth.push(auth);
    const { status, body } = handler(new URL(req.url ?? "/", "http://127.0.0.1"), auth);
    res.writeHead(status, { "content-type": "application/json" });
    res.end(JSON.stringify(body));
  });
  return new Promise((resolve) => server.listen(0, "127.0.0.1", () => resolve({ port: (server.address() as { port: number }).port, server, seenAuth })));
}

test("real server: proof matches, token never sent", async () => {
  const s = await serve((url) => ({ status: 200, body: { ok: true, proof: healthProof(TOKEN, url.searchParams.get("nonce") ?? "") } }));
  try {
    assert.equal(await checkHealth(s.port, TOKEN), "ok");
    assert.deepEqual(s.seenAuth, []);
  } finally {
    s.server.close();
  }
});

test("squatter: wrong or missing proof is an impostor, token never sent", async () => {
  for (const body of [{ ok: true }, { ok: true, proof: "00".repeat(32) }, { ok: true, proof: healthProof("other", "x") }]) {
    const s = await serve(() => ({ status: 200, body }));
    try {
      assert.equal(await checkHealth(s.port, TOKEN), "impostor");
      assert.deepEqual(s.seenAuth, []);
    } finally {
      s.server.close();
    }
  }
});

test("nothing listening is down", async () => {
  const s = await serve(() => ({ status: 200, body: {} }));
  const port = s.port;
  await new Promise((r) => s.server.close(r));
  assert.equal(await checkHealth(port, TOKEN, 500), "down");
});
