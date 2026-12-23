import { describe, expect, test } from "bun:test";
import { inlineScripts } from "./checkPages";
import { resolvePath } from "./serve";

describe("resolvePath", () => {
  test.each([
    ["/", "/site/index.html"],
    ["/catfu/", "/site/catfu/index.html"],
    ["/catfu/index.html", "/site/catfu/index.html"],
    ["/a%20b.html", "/site/a b.html"],
  ])("serves %s", (url, file) => {
    expect(resolvePath("/site", url)).toBe(file);
  });

  test.each(["/../etc/passwd", "/%2e%2e/etc/passwd", "/..%2fetc", "/.git/config", "/a/.env", "/%", "/%00"])(
    "refuses %s",
    (url) => {
      expect(resolvePath("/site", url)).toBeNull();
    },
  );
});

test("the gallery shows the same aircraft as the micrografix page", async () => {
  // Both are written by scripts/drawAircraft.py. This fails if only one was updated.
  const shape = async (file: string) =>
    (await Bun.file(`${import.meta.dir}/../${file}`).text()).match(/<g id="jf-q">.*?<\/g><\/g>/s)?.[0];
  const page = await shape("micrografix/index.html");
  expect(page).toContain('data-part="wing"');
  expect(await shape("index.html")).toBe(page);
});

describe("inlineScripts", () => {
  test("keeps the page's line numbers", () => {
    expect(inlineScripts("<html>\n<script>\nlet a;\n</script>")).toEqual(["\n\nlet a;\n"]);
  });
  test("skips data and import maps", () => {
    const html =
      '<script type="importmap">{}</script><script type="application/json" id="m">{}</script><script>a;</script>';
    expect(inlineScripts(html)).toEqual(["a;"]);
  });
  test("skips external scripts and pages without any", () => {
    expect(inlineScripts('<script src="x.js"></script><p>hi</p>')).toEqual([]);
  });
});
