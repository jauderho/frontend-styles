# AESTHETIC_CONTRACT.md: "micrografix"

> **Purpose.** The binding design contract for the **micrografix** visual language. The reference
> implementation is [`index.html`](index.html). If this document and the code disagree, log it in §16;
> don't silently pick one. On visual matters this file beats `AGENTS.md`; on engineering, `AGENTS.md` wins.

## 0. Concept

- **Idea:** the small printed marks on an anime aircraft are its interface. They tell you who it is, what not to touch, and what to do first.
- **Emotional target:** competent, exact, a little heroic.
- **Signature:** one white, inked aircraft, drawn from a single 3D model in four views. Pick an area and everything else sinks into the sky, in every view at once.
- **Domain:** anything with parts and procedures: hardware docs, service tools, spec pages, launch pages for physical products.
- **Touchstones:** 1980s and 90s mecha line art, aircraft stencilling, general-arrangement drawings, waterslide decal sheets.
- **Not:** a neon HUD, a hacker terminal, or fan art. No existing franchise's machine, emblem, colour scheme or typeface. The unit, codes and insignia are invented; never use a real nation's.

## 1. Philosophy

1. **A mark is an instruction.** If a marking doesn't identify, warn or explain, delete it. Random codes and filler microtext are the cliché this style exists to avoid.
2. **Few marks, where a real one would be.** See §7. Restraint is what makes them believable.
3. **Size follows distance.** See §3.
4. **Colour has one job each.** Sky is the field, white is the aircraft, red is paint and limits.
5. **Flat and inked.** One paint colour, one shadow tone and a line. No gradients, glow or blur.

## 2. Non-negotiables

- Dark by default, with a persisted light theme. Both are designed.
- Colours come from §4 tokens. Decal SVGs repeat the ink hexes, because they must survive being copied out (§16). The aircraft's own shades live in its generated classes.
- WCAG AA in both themes, 44px targets, visible focus, full keyboard use, reduced motion honoured.
- All strings exist in English and Japanese, written natively. Japanese is real, correct maintenance language, never decoration.
- No horizontal scroll at 390, 768 or 1280px.

## 3. Typography

| Job                          | Face                        | Rule                                         |
| ---------------------------- | --------------------------- | -------------------------------------------- |
| Paint: numbers and unit code | Saira Stencil One           | Never for sentences or headings              |
| Everything you read          | Saira, width axis 75 to 125 | Headings 700 at 108% width; body 400 at 100% |
| Japanese                     | M PLUS 1p, 500 and 800      | 800 for headings and the area name           |

Markings are sized in metres on the model, for the distance they are read from:

| Distance | Answers             | On the aircraft                         |
| -------- | ------------------- | --------------------------------------- |
| 30 m     | Which aircraft?     | Number, bands, insignia: 0.36 to 0.75 m |
| 3 m      | What must I not do? | DANGER, RESCUE, NO STEP: 0.12 to 0.15 m |
| 30 cm    | What do I do first? | Placard beside the latch: under 0.10 m  |

Interface sizes: h1 `clamp(2.4rem, 4.3vw, 3.75rem)`, h2 `clamp(1.9rem, 3.2vw, 2.75rem)`, body 16px, captions 13px. Interface text never goes below 12px. Text inside `aria-hidden` artwork is exempt, because the page says the same thing. Aligned numbers are tabular. Sentence case, except on decals. No kickers above headings, no section numbers.

## 4. Tokens

Pigments are physical, so they are identical in both themes.

| Token                           | Value                                                   | Use                                                                       |
| ------------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------- |
| `--sky` / `--sky-2`             | light `#b9c6da` / `#c9d3e3`, dark `#202940` / `#2a354e` | The field behind the aircraft and decals; the circle and three-view sheet |
| `--on-sky`                      | light `#1c2742`, dark `#e8ecf4`                         | Text, dimension lines and the probe on sky                                |
| `--paper` / `--paper-2`         | `#c9d3e3` / `#dbe3ee`                                   | Decal paper and its hover, the same in both themes                        |
| `--ink` / `--ink-red`           | `#1c2742` / `#9e2b15`                                   | Line work on the aircraft and decals; warning ink                         |
| `--paint`, `--metal`, `--glass` | `#fafaf7` / `#77839a` / `#bfe0e4`                       | Aircraft surfaces only                                                    |
| `--band`                        | `#cf4f35`                                               | Painted bands only                                                        |

| Theme token                               | Dark                              | Light                             |
| ----------------------------------------- | --------------------------------- | --------------------------------- |
| `--bg`                                    | `#151b2a`                         | `#eef1f6`                         |
| `--plate` / `--plate-2`                   | `#1e2638` / `#2a344a`             | `#ffffff` / `#f5f7fa`             |
| `--rule` / `--control`                    | `#3a4660` / `#7f8cab`             | `#bcc6d8` / `#66738f`             |
| `--text` / `--text-2` / `--text-3`        | `#e8ecf4` / `#b8c2d6` / `#97a3bd` | `#1c2742` / `#414d69` / `#55617d` |
| `--accent` / `--on-accent` / `--accent-2` | `#b9c6da` / `#1c2742` / `#d3dcea` | `#1c2742` / `#ffffff` / `#33415f` |
| `--danger`                                | `#ff8a6b`                         | `#9e2b15`                         |

Lowest text pair: 5.0:1. Lowest control border: 3.7:1. Red means danger, a limit or an emergency action. There is no success green; "within limits" is said in words.

## 5. Layout

- 1280px container, 24px gutters (16px on phones).
- Full-width fields: sky for the hero, `--sky-2` for the drawing and decal sheet; decal hovers, the theme background for everything else.
- The first screen holds the headline, the aircraft, the picker and its answer.
- Corners are 6px, like an access panel. Nothing is pill-shaped.

## 6. Components

- **Button:** 44px, 6px corners, one filled primary per form.
- **Area picker:** a real radio group, so arrow keys work. Clicking the aircraft is a pointer shortcut to it. Nothing is picked on load, so the aircraft is first seen in its own paint. The picked area stays white, takes a 4-unit ink outline, and everything else sinks into the sky; its button inverts to text colour on background.
- **Service answer:** area name in vertical Japanese, title, one instruction, then torque, tool and interval. No box around it.
- **Three-view sheet:** top, side and front at one scale, each captioned with the dimension it shows.
- **Close-up:** a crop of the same drawing, never a separate illustration. Set `--w` so lines keep their weight.
- **Decal:** one SVG with a `viewBox`, two inks plus white, at most one icon, at most two languages. It must make sense alone at 160px wide.
- **Field:** 48px, `--control` border. Errors say what to enter. A logged value says what changed and offers Undo.

## 7. Drawing the machine

- All views come from one 3D model, so proportions always agree. The model is `scripts/drawAircraft.py`: change it there and run `uv run scripts/drawAircraft.py`, which redraws this page and the gallery plate. Never edit the paths by hand. The same run writes the model into the page as JSON, for the 3D view.
- It has to look airworthy: intakes run straight to nozzles, wings have pivots and flaps, boosters sit on the structure with faired noses, everything paired appears as a pair.
- **Exhaust:** every nozzle ends behind the fins and the deck, in one plane. No exhaust, missile launch or laser beam may cross another part of the aircraft.
- **Thrust:** boosters sit above the centre of mass and engines below it, so that together they push straight. Small thruster ports at the nose and tail turn the aircraft in orbit, so each direction needs a port at both ends.
- **No see-through parts:** every tube has a closed end. Nozzles have a wall, a rim and a dark bore, so no panel line shows inside them.
- **Everything is there for a reason:** weapons are built into the airframe, never bolted on. The main laser sits beside the engines that power it, in line with the nose, with its radiator facing open space. The defence domes sit where they can see, and together cover every direction.
- **Weapons, complete list:** under each wing one long missile and one pair of short ones; one short missile on each wingtip; one main laser along the keel; four defence lasers in low domes, two looking up and two looking down.
- In the three-quarter view, both intakes, both boosters and both wings are visible.
- White paint, one shadow tone. No camouflage, crew figures or exhaust trails.
- Line weights: silhouette 3.4, parts 1.7, panels 0.8, rivets dotted. The orthographic views omit rivets and wear.
- Markings, complete list: number on nose, one wing and tails; insignia on the other wing; unit code; red bands; RESCUE arrow; intake warning; NO STEP; one latch placard.

## 8. Lead readout

The heading of a results view _is_ the answer ("One joint is over its wear limit"), followed by what to do about it. Not a big number with a label.

## 9. Motion

Selecting an area sinks everything else 74% into the sky, in every view, and gives the area a heavy outline. The area keeps its own paint. Data bars move over 520ms, `cubic-bezier(0.2, 0.9, 0.25, 1)`. On load the aircraft closes the last few metres into frame, once. No scroll reveals, loops or parallax. Reduced motion jumps to the end state.

The aircraft can turn. Pointing at it turns it slowly, one turn in nine seconds, until the pointer leaves; a click, a tap or "Spin the aircraft" gives one quick turn. It always comes to rest in the drawing's own pose.

- **No step at either end.** The page opens with the SVG. Once it has settled, the 3D aircraft fades in exactly over it, standing still, and stays. Turning therefore starts and stops on the same picture from the same renderer. It has the drawing's camera, line weights, rivets, wear, shading and paint; differences are a pixel at most, along the lines.
- **No jerk.** Every move is one fifth-order curve that takes over the current angle, speed and acceleration, so it can be interrupted at any point.
- **One place, one size.** The aircraft turns on its own middle, in the middle of the stage, always the same distance away. It moves from the drawing's pose to that place once at the start and back once at the end, over 1.4 seconds, however many turns there are.
- **Fast enough.** A frame has 9 ms. Outlines are worked out only near edges. A computer that needs longer gets fewer pixels while the aircraft moves and all of them at rest.

With reduced motion or data saving, nothing loads until someone asks, and with reduced motion each press moves it an eighth of a turn and nothing moves in between.

## 10. Data

Hand-built HTML and CSS bars, zero baseline, sorted worst first, values in their own column. Limits are dashed and labelled with name and value. Bars are neutral; only values over the limit turn `--danger`, and they also say "over".

## 11. Accessibility

The drawings are `aria-hidden`; the picker, the service answer and the captions carry the same content. The service answer, copy status and readout are live regions. Focus rings on sky use `--on-sky` through `--ring`.

## 12. Voice

Headings name the thing: "KR-07 Kestrel", "General arrangement", "Marking sizes". No slogans, no questions and no lines about what the markings mean.

Service-manual English: imperative, specific, with numbers and units. "Turn the red handle a quarter left, then stand clear." No lore, no hype, no invented acronyms.

## 13. Budget

One self-contained `index.html`, no build step, fonts from Google Fonts. Under 330 KB uncompressed (about 95 KB gzipped); about 145 KB of that is the four drawings and 80 KB the 3D model. three.js is the one library, about 430 KB compressed. It comes from jsDelivr at a pinned version with integrity hashes, and only after the page has settled. If it can't load, or the graphics context is lost, the drawing stays. Inline JavaScript passes strict type checking through JSDoc (`bun run verify`).

## 14. Do not

- ❌ Neon on black, scanlines, glitch effects, targeting reticles over content.
- ❌ Filler barcodes, coordinates, serials or kanji.
- ❌ Real national insignia, rising-sun rays, franchise likenesses.
- ❌ Hazard stripes as a border or background. They are a decal and mark a hazard.
- ❌ Gradients, glows, drop shadows.
- ❌ The stencil face for words.

## 15. Checklist

- [ ] Every mark identifies, warns or explains, and is on the list in §7.
- [ ] Paired parts appear as pairs in every view.
- [ ] The aircraft is white, and so are both fins; a picked area stays white while the rest sinks into the sky.
- [ ] `uv run scripts/drawAircraft.py --dryrun` says both pages are up to date.
- [ ] Both themes and both languages checked at 390, 768 and 1280px.
- [ ] The first and last 3D frames line up with the drawing.
- [ ] Contrast computed, targets measured, picker driven by keyboard.
- [ ] `bun run verify` passes.

## 16. Governance

| Date       | Decision                                                              | Why                                                                  |
| ---------- | --------------------------------------------------------------------- | -------------------------------------------------------------------- |
| 2026-12-22 | The accent fills a large region, against the template's 10% guideline | Sky is the setting here; a small accent would read as trim           |
| 2026-12-22 | Decal SVGs contain raw ink hexes                                      | They are copied out of the page and must stand alone                 |
| 2026-12-22 | No loading state                                                      | All data is local and synchronous                                    |
| 2026-12-23 | The mech was replaced by an interceptor                               | It reads better as line art, and its markings have real counterparts |
| 2026-12-23 | Military markings and stores are allowed                              | Requested; they stay invented and few                                |

| Date       | Version | Change                                            |
| ---------- | ------- | ------------------------------------------------- |
| 2026-12-22 | 1.0     | Initial contract, written with the reference page |
| 2026-12-23 | 2.0     | New subject, palette, layout and three-view sheet |
| 2026-12-23 | 2.1     | The aircraft turns in 3D                          |
| 2026-12-23 | 2.2     | Longer boosters, closed nozzles, listed weapons   |
