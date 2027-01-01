// Bundles the node.script agent (docs/design/phase-5.md 4.1).
//   node build.mjs           -> ../dist/agent.js (single CJS file, max-api external) and ../dist/agent.json
//   node build.mjs --tests   -> dist-test/*.test.js (one bundle per test file)
import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { readdirSync, rmSync, mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const tests = process.argv.includes("--tests");

/**
 * The commit this build is made from (docs/design/panel-update.md 5.1). The Update button passes it in;
 * a build by hand asks git and marks a tree with changed tracked files as `-dirty`.
 */
function commit() {
  const given = process.env.ABLETON_CC_BUILD_COMMIT ?? "";
  if (/^[0-9a-f]{40}$/.test(given)) return given;
  const git = (...args) =>
    execFileSync("git", ["-C", here, ...args], { encoding: "utf8", timeout: 5000, stdio: ["ignore", "pipe", "ignore"] }).trim();
  try {
    const head = git("rev-parse", "HEAD");
    return git("status", "--porcelain", "--untracked-files=no") ? `${head}-dirty` : head;
  } catch {
    return "unknown";
  }
}

const info = { commit: commit(), build: new Date().toISOString() };

const common = {
  platform: "node",
  format: "cjs",
  target: "node18",
  bundle: true,
  // max-api exists only inside Max; ws's native add-ons are optional.
  external: ["max-api", "bufferutil", "utf-8-validate"],
  loader: { ".md": "text", ".html": "text", ".json": "json" },
  define: { __BUILD__: JSON.stringify(info.build), __COMMIT__: JSON.stringify(info.commit) },
  logLevel: "warning",
  legalComments: "none",
};

if (tests) {
  const outdir = join(here, "dist-test");
  rmSync(outdir, { recursive: true, force: true });
  mkdirSync(outdir, { recursive: true });
  const entryPoints = readdirSync(join(here, "test"))
    .filter((f) => f.endsWith(".test.ts"))
    .map((f) => join(here, "test", f));
  await build({ ...common, entryPoints, outdir, sourcemap: "inline" });
  console.log(`built ${entryPoints.length} test bundles -> dist-test/`);
} else {
  const outfile = join(here, "..", "dist", "agent.js");
  const result = await build({ ...common, entryPoints: [join(here, "src", "main.ts")], outfile, metafile: true });
  // update.ts reads it to see which commit dist/agent.js was built from.
  writeFileSync(join(here, "..", "dist", "agent.json"), JSON.stringify(info) + "\n");
  const bytes = Object.values(result.metafile.outputs)[0].bytes;
  console.log(`built ../dist/agent.js (${(bytes / 1024).toFixed(0)} KiB)`);
}
