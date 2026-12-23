# AESTHETIC_CONTRACT.md: catfu

The binding design contract for **catfu**, cassette futurism. [`index.html`](index.html) is the reference page: the cobalt cm-1, a machine that backs up six sources to LTO tape every night. If this file and the page disagree, say so; don't pick one quietly.

## 0. The idea

**The page is one machine.** Not a dashboard with retro styling, but a single cobalt unit standing on a desk, with everything you need on its front. Someone should be able to imagine picking it up.

**Every piece of hardware carries information or does something.** If a part would only be decoration, find it a job or leave it out. This is what separates the style from nostalgia.

| Hardware           | What it tells you or does                                                                    |
| ------------------ | -------------------------------------------------------------------------------------------- |
| Reels in the deck  | Progress. Tape winds from the cartridge to the machine's reel by area, so the radii are true |
| Reel speed         | How fast data moves; the fuller reel turns slower                                            |
| Reel on the shelf  | Blue ring: written. Brown: blank                                                             |
| Cartridge shell    | Cream: ordinary. Dark with a padlock: locked. Orange edge: stopped early                     |
| Empty dashed slot  | That tape is in the deck                                                                     |
| Speaker grille     | 30 nights of history, one hole for each source and night                                     |
| Dot display        | What is running, how far, how long, and speed over time                                      |
| Mechanical counter | Gigabytes written                                                                            |
| Fader and dials    | Speed limit, start time, nights to keep                                                      |
| Bar meter          | How full the shelf is                                                                        |

Sources: compact cobalt samplers and pocket recorders, avionics panels in amber on black, blue terminal keyboards. Take the approach, not the products: no real brand names, logos or copied layouts.

An LTO cartridge has **one reel**, a square shell with a cut corner, a sliding door on the side and a lock switch at the bottom. The second reel belongs to the machine and stays in it. Don't draw two reels in a cartridge.

## 1. Never

- A dark page with bordered cards and one blue accent. That is any dashboard, and it was tried here and dropped.
- A panel floating by itself. Panels are plates in the machine's front, 3px apart, with the dark seam showing.
- Scan lines, glitches, flicker, blinking, fake boot text, or invented part numbers.
- Slogans. Labels name things: "speed limit", "keep tapes", "last 30 nights".
- A second accent. Orange means recording or a fault, nothing else.

## 2. Tokens

The machine is the same cobalt in both themes. Only the desk changes: near black, or pale grey.

| Token                                  | Value                         | Use                                    |
| -------------------------------------- | ----------------------------- | -------------------------------------- |
| `--body-hi` `--body` `--body-lo`       | `#2368b2` `#1d5fa6` `#18528f` | The moulding, lit from above           |
| `--seam`                               | `#0a2b4f`                     | Gaps between plates                    |
| `--silk` `--silk-dim`                  | `#ffffff` `#dbeafa`           | Printed text on the body               |
| `--lit`                                | `#f1f9ff`                     | Dots, lamps, keys that are on, focus   |
| `--orange` `--on-orange`               | `#ff6a2b` `#1d0a00`           | Recording, faults, and text on them    |
| `--cream` `--on-cream`                 | `#ece8dd` `#14202c`           | Cartridges and the main button         |
| `--teal`                               | `#1c93a8`                     | The second stripe on a cartridge label |
| `--glass` `--amber` `--amber-dim`      | `#0a1018` `#ff9a3d` `#d07a2c` | The log screen                         |
| `--desk` `--ink` `--ink-dim` `--alarm` | set by theme                  | Everything outside the machine         |

## 3. Light and depth

One light, from the top left. Raised parts have a bright top edge, a dark lower edge and a short shadow. Recesses (the cartridge cradle, fields, the shelves) have a shadow inside their top edge. Gradients are allowed only to model this, never as decoration.

Corners: 16px on the machine, 4px on plates, round for keys and dials. The machine casts one soft shadow on the desk, and so do cartridges lying on it.

## 4. Type

- **Archivo**, 118 to 125% wide, 650 to 750: headings, the nameplate, control values.
- **IBM Plex Mono**, 400 to 600: everything else, with tabular figures.
- **Dot matrix**: the display only. A 5 by 7 font drawn on a 96 by 47 grid, never a web font.

All lowercase. Body 14px. Nothing under 12px, apart from print on a drawn cartridge, which is always repeated beside it or in its accessible name.

## 5. Layout

- The keys sit in a two-column block on the left: five pages, then light, clock speed and stop all. The rest of the front changes with the page.
- From 1160px down, the keys become one row along the top. From 720px down, two rows of four, one column of plates, and the display and problems come first.
- The grille shows 30 nights, 21 or 9, whatever fits with holes still easy to hit.
- Tonight's cartridges lie on the desk, below the machine.

## 6. Controls

- **Round key:** pages and on/off switches. On means down and lit. Always has a printed name.
- **Slab key:** what you can do to the tape in the deck. Orange dot, triangle, square, padlock.
- **Button:** raised plate. One cream button to a panel, for the thing to do next.
- **Fader and dial:** a native range input lies invisibly over the moulding, so keyboard, touch and screen readers work. The value is always written underneath.
- **Rocker:** on/off in forms, over a native checkbox, with the word on it.

## 7. What needs you

One panel lists problems in order, each with what happened, why, and a button that fixes it. With no problems it says so. Every action can be undone from the top strip; only a restore asks first.

## 8. States

Every state has a shape as well as a colour: a good night is a dot, a failed one a diamond, a waiting one a ring, a running one a half-filled circle. The display has loading, empty and error screens. Searches that find nothing offer the way back. The Parts page shows them all.

## 9. Motion

- Keys go down in 70ms, linear. A cartridge drops into the deck in five steps.
- Reels turn only while data moves. Nothing else moves by itself.
- With reduced motion the reels stand still; the counter and the display still update.

## 10. Accessibility

- Text is at least 4.5:1 on the lightest part of the body. Lamps and diamonds have a dark rim, because orange on cobalt is too close.
- The dot display is hidden from screen readers and repeated as a sentence. The grille is a grid with arrow keys, and each hole has a full name.
- Targets are 44px, apart from holes and cartridge spines, which are at least 24px one way and have a larger equivalent on the same page.
- Redrawing never loses the focus.

## 11. Voice

Short, plain, lowercase. Say what happened and what to do: "mail stopped at 01:18. another program had the mailbox open." Buttons say what they do: "keep 30 nights", not "optimize".

## 12. Before you ship

- [ ] Every piece of hardware has a job from the table in §0, or a new one.
- [ ] It still reads as one object at 390, 768 and 1280px, in both themes.
- [ ] Orange appears only for recording and faults.
- [ ] Each action can be undone or asks first.
- [ ] It works with the keyboard alone and with reduced motion.
- [ ] `bun run verify` passes.
