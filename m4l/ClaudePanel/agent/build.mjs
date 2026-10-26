// Bundles the node.script agent (docs/design/phase-5.md 4.1).
//   node build.mjs           -> ../dist/agent.js (single CJS file, max-api external)
//   node build.mjs --tests   -> dist-test/*.test.js (one bundle per test file)
import { build } from "esbuild";
import { readdirSync, rmSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const tests = process.argv.includes("--tests");

const common = {
  platform: "node",
  format: "cjs",
  target: "node18",
  bundle: true,
  // max-api exists only inside Max; ws's native add-ons are optional.
  external: ["max-api", "bufferutil", "utf-8-validate"],
  loader: { ".md": "text", ".html": "text", ".json": "json" },
  define: { __BUILD__: JSON.stringify(new Date().toISOString()) },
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
  const bytes = Object.values(result.metafile.outputs)[0].bytes;
  console.log(`built ../dist/agent.js (${(bytes / 1024).toFixed(0)} KiB)`);
}
