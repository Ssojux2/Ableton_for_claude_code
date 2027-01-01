import assert from "node:assert/strict";
import { chmodSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { nullLogger } from "../src/log";
import { ensureMcpServer, spawnedServerAlive, stopSpawnedServer } from "../src/serverLauncher";

function freePort(): Promise<number> {
  return new Promise((resolve) => {
    const s = createServer();
    s.listen(0, "127.0.0.1", () => {
      const { port } = s.address() as { port: number };
      s.close(() => resolve(port));
    });
  });
}

/** A stand-in for `uv`: the first run is killed by a signal, later runs answer /health until stdin closes. */
const STUB = `#!${process.execPath}
const fs = require("node:fs"), http = require("node:http"), crypto = require("node:crypto");
const runs = __dirname + "/runs";
fs.appendFileSync(runs, "x");
if (fs.readFileSync(runs, "utf8").length === 1) process.kill(process.pid, "SIGKILL");
else {
  const port = Number(process.argv[process.argv.indexOf("--port") + 1]);
  const token = fs.readFileSync(__dirname + "/token", "utf8").trim();
  http.createServer((req, res) => {
    const nonce = new URL(req.url, "http://127.0.0.1").searchParams.get("nonce");
    res.end(JSON.stringify({ proof: crypto.createHmac("sha256", token).update("ableton-cc-health:" + nonce).digest("hex") }));
  }).listen(port, "127.0.0.1");
  process.stdin.on("end", () => process.exit(0)).resume();
}
`;

test("a server killed by a signal (no exit code) counts as exited: gives up early and respawns", async () => {
  const dir = mkdtempSync(join(tmpdir(), "panel-launcher-"));
  try {
    writeFileSync(join(dir, "token"), "t0ken-for-tests\n");
    writeFileSync(join(dir, "uv"), STUB);
    chmodSync(join(dir, "uv"), 0o755);
    const cfg = { httpPort: await freePort(), root: dir, uv: join(dir, "uv"), spawn: true, tokenPath: join(dir, "token"), logDir: dir };

    assert.equal(spawnedServerAlive(), false, "nothing started yet");
    const t0 = Date.now();
    await assert.rejects(ensureMcpServer(cfg, nullLogger, 20, 4000), /not reachable/);
    const took = Date.now() - t0;
    assert.equal(readFileSync(join(dir, "runs"), "utf8"), "x");
    assert.equal(spawnedServerAlive(), false, "it was killed");

    assert.deepEqual(await ensureMcpServer(cfg, nullLogger, 20, 4000), { spawned: true });
    assert.equal(readFileSync(join(dir, "runs"), "utf8"), "xx", "spawned again");
    assert.equal(spawnedServerAlive(), true);
    stopSpawnedServer();
    assert.equal(spawnedServerAlive(), false);
    assert.ok(took < 3000, `noticed the exit instead of polling to the deadline (${took} ms)`);
  } finally {
    stopSpawnedServer();
    rmSync(dir, { recursive: true, force: true });
  }
});
