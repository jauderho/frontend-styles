# AESTHETIC_CONTRACT.md — "Cyberdeck"

> **Purpose.** This is a binding design contract for the **Cyberdeck** visual style. You (the implementing model — Claude, Codex, or otherwise) did not author this visual direction; it is fixed here and already shipped in the reference implementation. Your job is to produce UI that looks as if it came from a single, opinionated senior designer building a technical instrument panel. Do not improvise the aesthetic. Do not "modernize" the palette. Follow the rules; deviate only where this document explicitly grants latitude.
>
> **How to use.** Read the entire file before writing any UI code. Treat the token block in §3 as the single source of truth for color, type, and surface values. Reference tokens by name (`--bg2`, `--sky`, `--rose`…) — never invent a new color. When in doubt, choose the more restrained option. End every UI task by running the **Compliance Checklist** (§10) against your own output.
>
> **Provenance.** The palette and type came from `jauderho/synoanalyzer`. The reference implementation is now `cyberdeck/index.html` in this repo, an admin dashboard. When this document and that page disagree, flag it; don't silently pick one.

---

## 0. Design philosophy (the "why," in five lines)

1. **Equipment, not a brochure.** A deep-space navy canvas with dense, precise data that stays calm under load. The screen opens on what needs attention, not on a summary of everything.
2. **Two voices: sans for chrome, mono for data.** Outfit carries everything operational (labels, headings, body, numbers); JetBrains Mono is reserved for anything _literal_ — file paths, IDs, destinations, commands, code. **This split is the identity.**
3. **Cyan is structural; the spectrum is semantic.** One structural accent — sky/cyan — owns chrome, active states, focus, and links. A disciplined multi-hue set (green/amber/rose/violet/teal/orange) carries _meaning_ (severity, category, status) — never decoration.
4. **Colour means attention.** A healthy machine is grey. Red, amber and blue appear only on what needs someone, so a fault can be found from across the room. No gradients and no glow.
5. **Dark-first, legible-always.** Dark is the native theme; light is a tuned equal, never an afterthought. WCAG AA contrast is a hard floor — tertiary text was deliberately tuned to clear 4.5:1 in _both_ themes.

---

## 1. Non-negotiables (violating any of these is a failed task)

- **Default to dark mode** with a working light/dark toggle, persisted via `localStorage`, applied as `data-theme="dark|light"` on `<html>`. (Cyberdeck ships as standalone single-file apps — `localStorage` is expected here.)
- **Tokens only.** All colors come from the §3 `[data-theme]` blocks. No new hex, no off-palette hue. Per-item "series" colors come only from the sanctioned categorical array (§3).
- **Two fonts, strictly split.** **Outfit** (sans) for all chrome/UI/labels/headings/numbers; **JetBrains Mono** for literal data only (paths, IDs, destinations, filenames, commands, inline code, code). Never set a label/heading/body in mono; never set a path/ID/command in sans. Forbidden as primary faces: Inter, Roboto, Arial, SF Pro, Geist, any serif.
- **Sky is structural, not semantic.** `--sky` is reserved for chrome: the active-tab ring, focus, links, primary buttons. It is **not** a category color and **not** a status. Meaning is carried by green/amber/rose/violet/teal/orange.
- **Legibility floor.** No text below **11px**; body base is **15px**. Aligned numeric readouts use `tabular-nums`. (The reference shipped a full pass purging all 9–10px text.)
- **Accessibility floor:** WCAG AA contrast (≥4.5:1 for text) in _both_ themes — verify computed pairs, don't eyeball; color is never the sole signal (pair it with a glyph, pill, border, or label); visible hover/focus on every interactive element; comfortable hit targets (icon buttons ≥36px).
- **Self-contained, zero-build.** One HTML file with an inline `<style>`; no framework, no bundler, no runtime dependency beyond Google Fonts. **All data-viz is hand-built CSS/SVG — no chart library.**

---

## 2. Typography

```
UI / chrome / labels / headings / numbers:  'Outfit', sans-serif                 (300, 400, 500, 600, 700)
Literal data / paths / IDs / code / glyph:   'JetBrains Mono', monospace          (400, 500, 600)
```

Loaded via a Google Fonts `<link>`:
`https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap`

| Role                             | Face           | Size                       | Weight           | Notes                                                              |
| -------------------------------- | -------------- | -------------------------- | ---------------- | ------------------------------------------------------------------ |
| Page heading / lead alert        | Outfit         | 26px                       | 600              | 22px on phones; the answer, in words (§7)                          |
| Card / panel heading             | Outfit         | 14–16px                    | 600              |                                                                    |
| Wordmark                         | Outfit         | 16px                       | 600              |                                                                    |
| Panel heading                    | Outfit         | 16px (14px inside a panel) | 600              | sentence case, no label above it                                   |
| Tab                              | Outfit         | 14px                       | 500 (600 active) |                                                                    |
| Body / detail                    | Outfit         | 13px                       | 400              | line-height 1.5–1.6                                                |
| Field label / caption            | Outfit         | 12–13px                    | 400–500          | sentence case, `--t2`                                              |
| Badge / pill / chip              | Outfit         | 11px                       | 500–700          | radius-full                                                        |
| Status                           | Outfit         | 13px                       | 500              | icon and word in the severity colour                               |
| **Mono data** (path / dest / ID) | JetBrains Mono | 11–13px                    | 400              | `--t2`                                                             |
| **Mono code chip**               | JetBrains Mono | 11px                       | 400              | `--bg1`/`--bg2` fill, 1px border, radius 4–5px, often `--sky` text |

Mono is for _data you could copy-paste_; sans is for _everything you read_. If a string is a label about data, it's sans; if it's the data itself, it's mono.

---

## 3. Design tokens — single source of truth

Two `[data-theme]` blocks. **Dark first, light second.** Every accent ships with a translucent `-D` fill (dark `.12` / light `.13`) used for pill/badge/chip backgrounds and soft icon tiles.

```
/* Backgrounds — cool, layered ink → navy */
                  DARK        LIGHT
bg        #07091a    /   #f0f4fc     page base (near-black navy / cool paper)
bg1       #0c1226    /   #e6edf8     recessed: header, tab-bar, tracks, chips, inset wells
bg2       #111930    /   #ffffff     cards / primary surface
bg3       #162040    /   #f8faff     raised: hover, active tab
border    #1c2d4a    /   #cdd8ee
borderL   #162440    /   #dce6f5     quiet inner divider (note: darker than `border` in dark)

/* Text — never pure #fff / #000 */
t1        #e8eeff    /   #0f1b35     primary
t2        #8ba3c5    /   #4a6585     secondary
t3        #7a93b4    /   #4f6580     muted labels — TUNED to clear AA (≈5.5:1 dark / ≈5:1 light)

/* Structural accent — sky/cyan (chrome, active, focus, links, primary) */
sky       #38bdf8    /   #02588a
skyD      rgba(56,189,248,.12) / rgba(2,132,199,.13)

/* Semantic + categorical — each with a matching -D fill (dark .12 / light .13) */
green     #34d399    /   #046a4c     good / success
amber     #fbbf24    /   #8a3e06     warning / medium severity
rose      #fb7185    /   #ab1035     bad / high severity / danger
purple    #a78bfa    /   #6d28d9     category (e.g. media)
teal      #2dd4bf    /   #0d5f59     category (e.g. local / apps)
orange    #fb923c    /   #99330a     category (e.g. cloud)

/* Per-item categorical series (assign by index; bright, for dots/bars/accent strips) */
['#38bdf8','#34d399','#a78bfa','#fbbf24','#fb7185','#2dd4bf','#fb923c','#e879f9','#a3e635','#f43f5e']
```

**Surface ladder:** `bg` (page) → `bg1` (recessed wells, tracks, chips, header, tab-bar) → `bg2` (cards) → `bg3` (raised/hover/active). Borders: `border` for card edges, `borderL` for quiet inner dividers.

**The `-D` rule:** a pill/badge/icon-tile is `background: var(--hueD)` + `color: var(--hue)` + (optional) `1px solid var(--hue)`. Neutral chips use `--bg1` + `--border` + `--t2`.

---

## 4. Spacing & layout

- **4px grid**; lean on the 8 / 10 / 12 / 14 / 18 / 20 / 24 / 26 / 32 rhythm. Card padding 12–24px.
- **Radius scale:** 8px (icon buttons, active tab) · 9–10px (buttons, icon tiles) · 12px (compact rows + the segmented tab-bar) · 14px (dialogs, popovers) · 16px (primary cards, coverage wrap, hero) · 20px (the drop-zone hero) · **100px** (pills/badges/chips) · 4–6px (inline code & flag chips).
- **Top bar:** sticky, 56px high, `--bg` at 84% with a 1px `borderL` bottom rule and **`backdrop-filter: blur(8px)`**; search on the left, last update time and theme button on the right.
- **Main:** `max-width: 1280px`, centered, padding `32px 28px` (→ `20px 16px` ≤900px).
- **Overview grid:** the lead across the top, then the drawing and its details in two equal columns. Below 1100px the drawing goes above the details.
- **Equal-height rows:** let grid stretch cells; don't opt out. Adjacent cards in a row share height.
- **No crowding:** absolutely-positioned popovers/tooltips are `position: fixed`, viewport-clamped, and flip above their anchor when there's no room below — verify clearance against bounding rects, not by eye.
- **Large-list performance:** repeated rows (`.task-card`, `.ret-row`, `.integ-row`, `.dir-card`) use `content-visibility:auto` + a `contain-intrinsic-size` estimate so thousands render instantly; **restore `content-visibility:visible` inside `@media print`** so nothing is skipped on paper.
- Verify reflow at **390 / 768 / 1280px**.

---

## 5. Components (match these recipes — don't invent parallel ones)

- **Panel** — `--bg2`, 1px `border`, radius 16, a 16px/600 heading and at most one control on its right. Divide the inside with `borderL` rules; never put a panel in a panel.
- **Shell** — a 208px sidebar (`--bg1`) with a 56px top bar holding search and the theme button. Below 860px the sidebar becomes a bottom bar with the same five links; nothing is hidden.
- **Segmented tab-bar** — container `--bg1`, radius 12, 1px border, 5px pad; tabs radius 8, 14px/500 `--t2`. Hover → `--bg2` + `--t1`. **Active → `--bg3` + 600 + a sky inset ring** `box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--sky) 50%, transparent), 0 2px 8px rgba(0,0,0,.3)`.
- **Command palette** — Ctrl K or ⌘K. Lists the actions open alerts need, then pages, then machines. `/` jumps to the machine search.
- **Status** — an icon and a word in the severity colour, no pill. A count badge uses the `-D` fill.
- **Severity ramp (canonical):** `high → rose`, `medium → amber`, `low → sky`, `resolved → green`, each with its own icon. Tint the whole item or give it a full border; never a coloured stripe down one side.
- **Category/type colors:** assign consistently (the reference uses home=sky, media=purple, vm=rose, backup=amber, apps=teal, general=`--t2`; cloud=orange, local=teal). Type badges = `-D` fill + hue text.
- **Icon tile** — 40px rounded square (radius 10), `-D` hue fill, with an icon from the page's SVG set. Used for alerts only.
- **Icon button** — 36×36, radius 8, `--bg2` + border; hover → `--bg3` + `--t1` + `--sky` border.
- **Button** (`.btn`) — Outfit 14/500, `--bg2`, 1px border, radius 9, 36px high (44px on touch screens). `.btn-primary` = solid `--sky` with `--bg` text, one per group. `.btn-danger` = `--roseD` fill with rose border and text. While working: `aria-busy="true"` and a label such as "Saving…".
- **Data table** — wrapper `--bg2` + radius 16 + `overflow-x:auto`; header row `--bg1`, 13px/600; 42px rows with `borderL` rules; names and paths in mono; numbers right-aligned. Headings sort and carry `aria-sort`. Selecting rows shows one bulk action that states the count. On phones keep name, one number and state.
- **Popover / tooltip** — `position:fixed`, `--bg2`, 1px border, radius 12–14, shadow `0 16px 48px rgba(0,0,0,.35)`; `pointer-events:none` until "pinned" (then `auto`); contains mono code chips. Auto-positioned + viewport-clamped.
- **Drop zone** — dashed 2px border card, radius 20; hover/drag → solid `--sky` border and `--skyD` fill.
- **Data states** — loading keeps the table's shape with grey bars; empty says how to add the first item; error says what happened and that the machines are fine, with Try again; out of date keeps the last readings under a notice with their time. All are on the Parts page.
- **Confirming** — anything that stops a service or deletes data opens a dialog that says what will happen, with the action as the button label and Cancel focused. Acknowledge needs no dialog; it offers Undo.
- **Forms** — label and one line of help on the left, control on the right. Check a field when the user leaves it; errors say what to enter. A bar counts unsaved changes and offers Discard.
- **Icons** — one inline SVG set, 24px grid, 1.75px stroke. No emoji and no text symbols such as ⚠ or ✓.

---

## 6. Motion

- Chrome transitions: **0.2–0.3s ease** on color/background/border/transform. Theme switch animates `background`/`color` at 0.3s.
- **Hovers** — background, border and text shift. Nothing lifts or slides.
- **Fills animate, numbers don't.** Progress bars animate `width` at 0.4s. There is **no digit-roll / odometer**.
- Tab content swaps instantly via display toggle — no heavy entrance animation.
- **No bounce, no parallax, no decorative motion.**
- Honor `prefers-reduced-motion: reduce` → near-zero durations, no transforms. (This is a required floor for new work.)

---

## 7. The lead: what needs you

The first screen of a dashboard answers three questions, in this order:

1. **What needs me?** The most urgent open alert, as the page heading, in words: "Disk 5 in nas-pool-0 is failing". Then one or two sentences on what it means and what is still safe, the action that fixes it, and Acknowledge.
2. **What comes after that?** The other open alerts, one line each.
3. **Where is it?** A drawing of the real thing (here, two racks to scale) with the fault marked in it. Selecting any part of the drawing opens its details beside it.

- When nothing is wrong, say so in the same place: "Nothing needs you".
- **No row of metric cards, and no score.** A number appears where it helps a decision, next to the thing it describes.
- **Every page reads from one set of data.** Counts, badges and headings are worked out from it, never typed in. Changing a limit in Settings opens or clears alerts straight away.
- Other subjects get their own drawing: a floor plan, a pipeline, a map, a calendar. Draw what the user already pictures.

---

## 8. Data visualization (hand-built CSS/SVG — no library)

Cyberdeck draws its own viz. No Recharts, no D3, no canvas lib.

1. **Line chart**: one series and one axis per chart, 2px line, light area fill, two gridlines. The value sits in the chart's heading and follows the pointer or the arrow keys, so no tooltip covers the line. Each chart has a "Show as a table" option.
2. **Track / breakdown bars** — a `--bg1` track (5–8px tall, radius 4) with a hue fill whose `width:%` animates at 0.4s. Lay out as `label | track | value%` grids; values in `tabular-nums`.
3. **Segmented matrices** — coverage/status grids built from table cells with round status tokens (`-D` fill ✓ / dim `--bg1` —); never a heatmap of arbitrary colors.
4. **Series coloring** — per-item dots/strips/bars pull from the categorical array (§3) by index. Two adjacent series must be **distinct hues, not tints** of one.
5. **Direct labeling.** Put the value on the bar/row (right-aligned `tabular-nums`), not in a separate legend, and mark the limit on the bar. Status is always also an icon, never color alone.
6. **Quiet chrome.** Tracks and dividers stay in `--bg1`/`--borderL`; the data (fills, hues) is the only loud thing. No 3D, no shadows on bars, no gradient fills.
7. **Tooltips/popovers** match the §5 popover recipe: `--bg2`, 1px border, radius 12–14, mono for any literal values.

---

## 9. Anti-patterns — DO NOT

- ❌ Cross the font split: mono for labels/headings/body, or sans for paths/IDs/commands/code. The split is sacred.
- ❌ Introduce a hex outside the §3 blocks, or a new accent hue. Series colors come only from the sanctioned array.
- ❌ Use `--sky` as a category or a status. Sky is chrome (active tab, focus, links, primary). Meaning lives in green/amber/rose/violet/teal/orange.
- ❌ Text below 11px; body below 15px; pure `#000`/`#fff` text or fills.
- ❌ Gradients of any kind.
- ❌ Glow. Shadows are only for things that float: dialogs, the toast, the unsaved-changes bar.
- ❌ Pull in a chart library, UI framework, or build step. Cyberdeck is one self-contained HTML file; viz is hand-built CSS/SVG.
- ❌ Ship a dark-only (or light-only) build, or let either theme fail AA contrast.
- ❌ Skip the print palette override — printing the dark theme wastes ink and is unreadable.
- ❌ Animate numbers with an odometer/digit-roll (that belongs to a different style), add bounce/parallax, or ignore `prefers-reduced-motion`.
- ❌ Convey status by color alone (always add a glyph/pill/label).
- ❌ Forget to restore `content-visibility` in print, leaving rows blank on paper.

---

## 10. Compliance checklist (run before declaring done)

- [ ] Dark is default; light/dark toggle works and persists to `localStorage` (`data-theme` on `<html>`); both themes checked deliberately (contrast, borders, the `-D` fills on white).
- [ ] Zero hex outside the §3 blocks; series colors from the sanctioned array; `--sky` used only structurally.
- [ ] Outfit for all chrome/UI/numbers; JetBrains Mono **only** for literal data (paths/IDs/destinations/commands/code/logo glyph); no crossover either direction.
- [ ] No text below 11px; body 15px; `tabular-nums` on aligned figures.
- [ ] `--t1`/`--t2`/`--t3` each clear WCAG AA (≥4.5:1) on `--bg`/`--bg1`/`--bg2`/`--bg3` in **both** themes — verified via computed contrast, not eyeballed.
- [ ] Signature elements present: the drawing with the fault marked in it, frosted (`blur`) top bar, sky inset ring on the current page and tab.
- [ ] Severity ramp (high rose / med amber / low sky / good green) and category hues applied consistently as glyph + pill + border + text — never color alone.
- [ ] Surface ladder respected: `bg2` cards, `bg1` recessed wells/tracks/chips, `bg3` raised/hover/active; radii from the §4 scale.
- [ ] The most urgent alert leads, as a sentence with its action; no metric cards; every count comes from the same data.
- [ ] Viz is hand-built CSS/SVG with no chart lib; values directly labeled; charts readable by pointer, arrow keys and table.
- [ ] `@media print` overrides both theme blocks to a light ink palette, hides navigation and controls, and sets `break-inside:avoid` on panels.
- [ ] `prefers-reduced-motion` honored; hover/focus/empty states present; icon buttons ≥36px.
- [ ] Single self-contained `index.html`; zero build/deps beyond Google Fonts; verified at 390 / 768 / 1280px.

---

## 11. Where the tokens live

Cyberdeck is **single-file by design** — there is no shared package and no per-app duplication to keep in sync.

| Concern                   | Home                                                                                                                                |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Color/surface/text tokens | inline `<style>` → `[data-theme="dark"]` / `[data-theme="light"]` blocks at the top of `index.html`                                 |
| Sample data               | the block marked "Data. Replace this block with your own API." in the script                                                        |
| Print palette             | the `@media print` block (redeclares both `[data-theme]` blocks; later source order + equal specificity overrides the active theme) |
| Fonts                     | the Google Fonts `<link>` in `<head>`                                                                                               |
| Theme state               | persisted in `localStorage`; applied as `data-theme` on `<html>`                                                                    |

Reference implementation: `cyberdeck/index.html`. Preview it with `bun run dev`; there is nothing to build.
