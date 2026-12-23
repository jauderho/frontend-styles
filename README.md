# frontend-styles

Five self-contained design languages, each committing to a single idea and following
it without compromise. Every theme is a standalone, zero-build `index.html` with an
inline `<style>` block, a binding `AESTHETIC_CONTRACT.md`, and a live reference page.

**Live site → <https://jauderho.github.io/frontend-styles/>**

A curated gallery of all five lives at the repo root — open it
[live](https://jauderho.github.io/frontend-styles/) or locally via
[`index.html`](index.html).

```
catfu        cassette-futurism — a cobalt backup deck
cyberdeck    deep-space telemetry — mission control
meridian     cinematic dark-luxury — descending into the dark
quiet-gilt   restrained heirloom-ledger — quiet wealth
micrografix  anime line art — a white fighter in four views
```

All five share a common floor: **dark-first** (with a light/dark toggle everywhere
except meridian, which is dark by design), WCAG AA
contrast verified in both themes, full keyboard operability, `prefers-reduced-motion`
honored, and no chart libraries — every data visualization is hand-built CSS/SVG.

---

## Design Language

### catfu — cassette-futurism

> _Reference page: a **backup deck**, an admin dashboard for nightly backups._

The whole page is one machine: a cobalt desktop unit in the manner of late-70s and 80s hardware,
standing on a dark or pale desk. Controls are moulded, lit from one side, and move when you press
them. Every part of the hardware carries real information:

- **The LTO cartridge** is the progress bar. Tape winds from its one reel, over the head, to the machine's own reel, by area, as in a real drive. On the shelf, the blue ring is what has been written.
- **The speaker grille** is the history: one hole for each source and night.
- **The dot display** shows what the deck is doing now, with its speed over time.
- **The fader and dials** set the speed limit, start time and how long tapes are kept.
- **A locked tape** has a dark shell and can't be erased.

The Parts page shows every control in every state, for reuse in other dashboards.

|            |                                                                                |
| ---------- | ------------------------------------------------------------------------------ |
| **Accent** | Cobalt `#1d5fa6` for the whole machine; orange `#ff6a2b` for recording, faults |
| **Type**   | Archivo Expanded (headings), IBM Plex Mono (body), dot-matrix (display)        |
| **Feel**   | Solid, tactile, a little playful; a thing, not a screen                        |

→ [view live](https://jauderho.github.io/frontend-styles/catfu/) · [contract](catfu/AESTHETIC_CONTRACT.md)

---

### cyberdeck — deep-space telemetry

> _Reference page: **an admin dashboard for 24 self-hosted machines**._

A deep-space navy canvas with data rendered like telemetry — dense, precise, calm
under load. The screen should read as a piece of equipment, not a brochure. The
identity is a strict **two-voice type split**: a humanist sans (Outfit) carries
everything operational, while a monospace (JetBrains Mono) is reserved for anything
_literal_ — file paths, IDs, destinations, commands, code.

The dashboard opens on the most urgent alert and what to do about it, above a drawing of
the two racks that shows where it is. It has five pages: overview, a sortable machine
table, alerts, a settings form, and **Parts**, which shows every control and its loading,
empty, error and out-of-date states for reuse.

|            |                                                                |
| ---------- | -------------------------------------------------------------- |
| **Accent** | Sky/cyan `#38bdf8` (structural) + a semantic spectrum          |
| **Type**   | Outfit (chrome/UI/numbers), JetBrains Mono (literal data only) |
| **Feel**   | Dense but calm; colour only where something needs attention    |

→ [view live](https://jauderho.github.io/frontend-styles/cyberdeck/) · [contract](cyberdeck/AESTHETIC_CONTRACT.md)

---

### meridian — cinematic dark-luxury

> _Reference page: **a private observatory in the high desert**._

Built around a single idea: **descending into the dark.** The canonical _Celestine_
palette is a glacial, near-monochrome winter night — deep slate-blue grounds, a cold
ice-blue accent, moonlit white type. The emotional target is **quiet awe**: standing
under a sky dark enough that the Milky Way is loud.

|            |                                                                  |
| ---------- | ---------------------------------------------------------------- |
| **Accent** | Cold ice-blue `#8fbfe6` (moonlight), rationed                    |
| **Type**   | Fraunces (serif voice), humanist grotesque (body), mono (labels) |
| **Feel**   | Cinematic, editorial, contemplative; atmosphere over flat fills  |

→ [view live](https://jauderho.github.io/frontend-styles/meridian/) · [contract](meridian/AESTHETIC_CONTRACT.md)

---

### quiet-gilt — restrained heirloom-ledger

> _Reference page: **a private wealth house**._

Calm, confident, quiet — an heirloom-ledger feel, not a fintech dashboard. **One gold
accent**, used sparingly, earns its weight; semantic green/red/amber exist only for
meaning, never decoration. Typography does the work: Newsreader serif gives headlines
and hero numbers their voice, Hanken Grotesk carries the UI, and hierarchy comes from
size, weight, and whitespace rather than boxes and borders. **No monospace anywhere** —
aligned numbers use tabular figures on the sans face.

|            |                                                            |
| ---------- | ---------------------------------------------------------- |
| **Accent** | Gold `#d4b87a` (dark) / `#9a7b2e` (light) — the one accent |
| **Type**   | Newsreader (serif headings/numbers), Hanken Grotesk (UI)   |
| **Feel**   | Restrained, premium, quiet; the answer first               |

→ [view live](https://jauderho.github.io/frontend-styles/quiet-gilt/) · [contract](quiet-gilt/AESTHETIC_CONTRACT.md)

---

### micrografix — anime line art

> _Reference page: the ground-crew guide to a **fictional two-seat interceptor**._

A white, inked aircraft with a few realistic markings, and a service guide to go with it. One
3D model supplies the three-quarter hero and a top, side and front sheet at a single
scale. The hero turns in 3D when you point at it or click it, in place and at one size. Pick an area and
everything else sinks into the sky, in every view, beside its service instruction.
Markings are sized by **reading distance** (30 metres, 3 metres, 30 centimetres). Includes
a sheet of fourteen decals that copy out as SVG, in English and Japanese.

|            |                                                                                                   |
| ---------- | ------------------------------------------------------------------------------------------------- |
| **Accent** | Sky as whole fields, `#b9c6da` by day and `#202940` in dark mode; red `#cf4f35` for painted bands |
| **Type**   | Saira (all reading), Saira Stencil One (numbers), M PLUS 1p (Japanese)                            |
| **Feel**   | Flat, inked, airworthy; no glow, no gradients                                                     |

→ [view live](https://jauderho.github.io/frontend-styles/micrografix/) · [contract](micrografix/AESTHETIC_CONTRACT.md)

---

## Repository layout

```
.
├── index.html              # curated gallery linking to all five themes
├── catfu/                  # cassette-futurism
├── cyberdeck/              # deep-space telemetry
├── meridian/               # cinematic dark-luxury
├── quiet-gilt/             # restrained heirloom-ledger
├── micrografix/            # anime line art
├── scripts/                # dev server and checks (Bun), aircraft drawing (uv)
```

Each theme directory contains its own `index.html` (the reference implementation) and
`AESTHETIC_CONTRACT.md` (the binding design contract). When the contract and the code
disagree, that's a bug to flag — not a choice to make silently.

## Running locally

Every page is a single self-contained HTML file; just open one in a browser. To serve
the whole gallery:

```bash
bun run dev
# then visit http://localhost:8731
```

## Checks

Tooling is [Bun](https://bun.com) only: no Node, npm or Biome. The pages need no
install or build. The only library is three.js, which micrografix loads from a CDN once the page
has settled. `bun install` only fetches types.

```bash
bun install
bun run verify   # format, lint, type-check, page scripts, tests
bun fmt          # apply formatting
```

Every page is covered, including the JavaScript inside each `index.html`, which is type-checked in
strict mode through JSDoc comments.

## Redrawing the micrografix aircraft

All four views come from one 3D model in `scripts/drawAircraft.py`. Edit the model, then:

```bash
uv run scripts/drawAircraft.py --dryrun --verbose   # draw it, write nothing
uv run scripts/drawAircraft.py                      # update micrografix/ and the gallery
```

It takes about 15 seconds. Without changes to the model, it leaves both pages exactly as they are.
