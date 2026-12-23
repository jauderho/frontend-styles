/**
 * Lint and type-check the inline <script> blocks of every page.
 *
 * `bun lint` and `bun check` do not read HTML, and all page code here is inline.
 * Each block is copied to a temporary directory, padded with blank lines so
 * reported line numbers match the HTML file, then removed afterwards.
 *
 * Usage: bun scripts/checkPages.ts [--verbose]
 *
 *   -v, --verbose   List the blocks being checked
 */
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { parseArgs } from "node:util";

const ROOT = resolve(import.meta.dir, "..");

const COMPILER_OPTIONS = {
  allowJs: true,
  checkJs: true,
  strict: true,
  noUncheckedIndexedAccess: true,
  noEmit: true,
  target: "ESNext",
  lib: ["ESNext", "DOM", "DOM.Iterable"],
  types: [],
  moduleDetection: "force",
  // Pages load three.js from a CDN through an import map; check them against its published types
  paths: { three: [resolve(ROOT, "node_modules/@types/three/index.d.ts")] },
};

/** Return each inline script body, padded so its line numbers match the page. JSON and import maps are data, so skip them. */
export function inlineScripts(html: string): string[] {
  return [
    ...html.matchAll(/<script(?![^>]*\s(?:src=|type="(?:application\/json|importmap)"))[^>]*>([\s\S]*?)<\/script>/gi),
  ].map((match) => {
    const body = match[1] ?? "";
    const start = match.index + match[0].indexOf(">") + 1;
    return "\n".repeat(html.slice(0, start).split("\n").length - 1) + body;
  });
}

async function run(cwd: string, args: string[]): Promise<boolean> {
  const child = Bun.spawn([process.execPath, ...args], { cwd, stdout: "inherit", stderr: "inherit" });
  return (await child.exited) === 0;
}

if (import.meta.main) {
  const { values } = parseArgs({ options: { verbose: { type: "boolean", short: "v", default: false } } });
  const dir = await mkdtemp(join(tmpdir(), "frontend-styles-"));
  try {
    const typed: string[] = [];
    for (const page of ["index.html", ...[...new Bun.Glob("*/index.html").scanSync(ROOT)].sort()]) {
      const blocks = inlineScripts(await Bun.file(join(ROOT, page)).text());
      for (const [index, code] of blocks.entries()) {
        const name = join(dirname(page), `index.html.${index + 1}.js`);
        await Bun.write(join(dir, name), code);
        typed.push(name);
        if (values.verbose) console.log(name);
      }
    }
    await Bun.write(join(dir, "tsconfig.json"), JSON.stringify({ compilerOptions: COMPILER_OPTIONS, files: typed }));
    const linted = await run(dir, ["lint", "--max-warnings", "0"]);
    const checked = await run(dir, ["check"]);
    if (!linted || !checked) process.exitCode = 1;
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}
