/**
 * Serve the gallery and every style page as plain static files.
 *
 * Usage: bun scripts/serve.ts [--port <n>] [--verbose]
 *
 *   --port <n>      Port to listen on (default 8731)
 *   -v, --verbose   Print each request
 *
 * Binds to localhost only. `bun ./index.html` is not used because its router
 * has no /<style>/index.html route, which the gallery links to.
 */
import { join, resolve, sep } from "node:path";
import { parseArgs } from "node:util";

const ROOT = resolve(import.meta.dir, "..");
const DEFAULT_PORT = "8731";

/** Map a URL path to a file under root, or null when it is hidden, malformed or outside root. */
export function resolvePath(root: string, pathname: string): string | null {
  let decoded: string;
  try {
    decoded = decodeURIComponent(pathname);
  } catch {
    return null;
  }
  if (decoded.includes("\0")) return null;
  if (decoded.split(/[\\/]/).some((segment) => segment.startsWith("."))) return null;
  const file = resolve(join(root, decoded.endsWith("/") ? `${decoded}index.html` : decoded));
  return file.startsWith(root + sep) ? file : null;
}

if (import.meta.main) {
  const { values } = parseArgs({
    options: {
      port: { type: "string", default: DEFAULT_PORT },
      verbose: { type: "boolean", short: "v", default: false },
    },
  });

  const server = Bun.serve({
    hostname: "localhost",
    port: Number(values.port),
    async fetch(request) {
      const { pathname } = new URL(request.url);
      const path = resolvePath(ROOT, pathname);
      const file = path === null ? null : Bun.file(path);
      const found = file !== null && (await file.exists());
      if (values.verbose) console.log(found ? 200 : 404, pathname);
      return found
        ? new Response(file, { headers: { "Cache-Control": "no-store" } })
        : new Response("Not found", { status: 404 });
    },
  });
  console.log(`Serving ${server.url.href}`);
}
