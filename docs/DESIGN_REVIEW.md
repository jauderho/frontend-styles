# Design review: December 2026

The gallery and its five styles, reviewed with Impeccable 4.13.20.

**Method.** Two isolated reviewers. One judged the design in the browser; the other ran Impeccable's detector and took measurements. Neither saw the other's results. Both looked at 1280px and 390px, dark, and light where a page has it. This replaces an earlier single-reviewer pass; its findings that still stand are included.

**Priority:** P1 broken, misleading or blocks someone · P2 clear weakness · P3 polish. _Measured_ means a number was read in the browser.

## Scores

Nielsen heuristics, 0 to 4 each. Heuristics that don't apply to a page are left out of its maximum.

| Page        | Score | Specific to its subject?                                                |
| ----------- | ----- | ----------------------------------------------------------------------- |
| micrografix | 26/40 | Yes, the most of the set. Scored before the fixes below                 |
| gallery     | 20/28 | Only the plates; the frame around them is a familiar look               |
| cyberdeck   | 19/28 | Mostly not: gradient logo, emoji tabs and metric cards suit any product |
| meridian    | 16/24 | Partly: a familiar dark-luxury kit with a strong voice                  |
| quiet-gilt  | 16/24 | Yes, within the gold-on-black wealth genre                              |
| catfu       | 19/32 | Yes. The playable sequencer carries it                                  |

## Already fixed

**The five broken items from the first review:** cyberdeck's empty bar charts, meridian's missing phone menu, catfu's sideways scroll, catfu's keyboard-less sequencer, and catfu's headline font that never loaded.

**micrografix, from this review:**

- P1 The boosters had two dark ports that read as eyes. They now have faired noses.
- P1 The page opened with Booster selected, so a white aircraft looked part orange. Nothing is selected at first, and a picked area now gets a heavier outline instead of a colour.
- P2 One part number was used for two different parts.
- P2 The close-ups were too tight to place on the aircraft. They now include a landmark.
- P2 Logging a reading gave no summary and couldn't be undone. It now does both.
- P2 Decal labels for screen readers stayed in English in Japanese mode.
- P3 On phones the part menu was cut off, decal text fell to 9px, and decals didn't look clickable.

**The seven items this review put first:**

| Style      | Was                                                               | Now                                                                               |
| ---------- | ----------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| cyberdeck  | P1 "Open alerts 0, all clear" above a tab showing 3               | Every count comes from the alerts table, and the high alert is named              |
| quiet-gilt | P1 No navigation or main button on phones                         | A menu button with all links and the main button; Escape closes it                |
| catfu      | P2 Sequencer steps 13×13px on phones                              | Two rows of eight, 34×34px (_measured_)                                           |
| quiet-gilt | P2 Chart labels about 4px on phones                               | The chart is redrawn for narrow screens; labels are 13px (_measured_)             |
| several    | P2 Main buttons in catfu, meridian and quiet-gilt that do nothing | Each answers with a message that says it is a demo                                |
| two        | P2 Light-theme text below 4.5:1 in cyberdeck and quiet-gilt       | No text below 4.5:1, or 3:1 for large text, at 1280px (_measured_, 400 text runs) |
| meridian   | P2 "No moon, by design" beside a large, bright moon               | The moon is gone; the Milky Way takes its place                                   |

## The rest, by style

### catfu

- **P2** 28 groups of text are under 11px, down to 6px (_measured_). The contract allows 9px, so raise it there first.
- **P2** The active nav link turns blue on blue when hovered, 1.8:1 (_measured_).
- **P2** "spec" and "system" disappear from the phone header, with no menu.
- **P2** Blinking lights and three timers keep running under reduced motion.
- **P3** The "p" in "sampler" nearly touches the paragraph below.

### cyberdeck

- **P2** Tabs ignore arrow keys, though the copy promises a "keyboard-driven console".
- **P2** Section links vanish on phones, with no menu.
- **P2** The GitHub link shows ⌥, the Option key symbol.
- **P2** The copy icon by the install command is a `<span>`, so keyboards can't reach it.
- **P3** Emoji icons look like placeholders. Draw one set.

### meridian

- **P2** "Watch the film" leads to a section with no film.
- **P2** At 1280×800, "sky." wraps onto its own line and the buttons crowd the coordinates.
- **P3** The starfield still moves under reduced motion.
- **P3** Footer links are only 21 to 23px tall (_measured_).

### quiet-gilt

- **P2** The chart says "real growth" but plots inflation as a separate line. "Growth of $1, after fees" is accurate.
- **P2** In Chinese, the label crowds "$4.2B" and headlines are artificially slanted.
- **P2** The gold stripe on the left of cards is a stock pattern, used four times.
- **P3** The third figure in the hero card wraps to its own row.

### Gallery

- **P2** "01 accent colour, each" isn't true of any plate.
- **P2** No work is visible on the first screen. Drop the statistics and bring the plates up.
- **P3** Labels are 10.5px, one is 8px (_measured_).

### micrografix, still open

- **P2** The page does five separate jobs. Linking the wear log to the aircraft, so picking a part also shows its reading, would tie them together.
- **P3** The header takes 112px of a phone screen.

### Repo

- **P2** The root `AESTHETIC_CONTRACT.md` is empty, though `AGENTS.md` calls it binding.
- **P2** Only quiet-gilt and micrografix can be translated, which `AGENTS.md` requires of all.

## Biggest opportunity

Make each page behave like one believable product. The same three faults recurred: buttons that do nothing, navigation that disappears on phones (still true of catfu and cyberdeck), and claims the page contradicts. Adding those three checks to every contract would lift the whole set.

## Detector results set aside

Most remaining detector hits are deliberate: LED and CRT glow in catfu and cyberdeck, miniatures of other styles in the gallery, and padding warnings on tables and segmented controls. Not tested: quiet-gilt's Chinese mode by measurement, and real screen readers.
