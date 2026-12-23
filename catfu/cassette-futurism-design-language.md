# Cassette Futurism × Teenage Engineering — Web Design Language Reference

## Overview

Cassette Futurism is a retrofuturistic aesthetic rooted in the industrial hardware design of the late 1960s through mid-1980s — CRT terminals, analog synthesizers, aerospace instrumentation, and early personal computers. When filtered through the lens of Teenage Engineering (TE), the aesthetic becomes disciplined and contemporary: stripped of nostalgia kitsch, it becomes a rigorous design philosophy grounded in constraints, function-first hierarchy, and industrial material honesty.

This document translates that physical design language into its web equivalents — fonts, color tokens, layout rules, component patterns, and interaction behaviors.

---

## Typography

### The Teenage Engineering Typographic Philosophy

Teenage Engineering uses a custom typeface called **Univers TE** (variants: Univers TE 20 Thin, Univers TE 40 Light) across all product surfaces, packaging, and their website[cite:22]. It is a narrow, light-weight adaptation of the classic Univers grotesque — the opposite of assertive brand typography. The governing principle is **lowercase by default**: all product labels, navigation, product names, and body copy are set in lowercase, a deliberate philosophical stance that removes typographic hierarchy based on grammar rather than meaning[cite:23].

Hardware labels (the silk-screened abbreviations on physical controls) are the sole exception — they appear in 3–4 character ALL-CAPS monospace, echoing the terse function labeling of scientific instruments.

### Recommended Web Font Stack

| Role                    | Primary Font                         | Fallback Stack             |
| ----------------------- | ------------------------------------ | -------------------------- |
| Display / Headers       | `PP Neue Machina` or `Space Grotesk` | `system-ui, sans-serif`    |
| Body / Labels           | `IBM Plex Mono` or `JetBrains Mono`  | `'SF Mono', monospace`     |
| Data / Readouts / Specs | `Space Mono` or `Fira Code`          | `'Courier New', monospace` |
| Pixel / Display Accent  | `Press Start 2P` or `Pixelify Sans`  | bitmap fallback            |

All of the above are available via Google Fonts or npm. For closest TE fidelity, `IBM Plex Mono Light` at reduced weight is the most accessible match to Univers TE 40 Light's feel in a monospace context.

### Typographic Rules

- **All text lowercase** as a global default — apply `text-transform: lowercase` at the body level
- **No typographic decoration**: no underlines on non-links, no italic for emphasis, no bold for body text — weight variation is the only hierarchy tool
- **Tight letter-spacing**: `letter-spacing: -0.01em` to `-0.02em` for display sizes
- **Label style**: `font-size: 9–11px`, `letter-spacing: 0.08em`, `text-transform: uppercase`, `opacity: 0.55` — mimics silk-screened chassis labels
- **Line height**: `1.4` for body, `1.1` for display — compact, instrument-panel density
- **No mixed typeface decorativeness** — one monospace or one grotesque per surface, not both unless functionally justified

---

## Color System

The TE palette is exactly five core colors with no gradients, no transparency ramps, and no half-tones[cite:23]. Everything is flat and full-value.

### CSS Design Tokens

```css
:root {
  /* ── Teenage Engineering Core ── */
  --te-orange: #FF6600; /* primary action, CTA, recording indicator */
  --te-black: #000000; /* true black — not #111, not #1a1a1a */
  --te-white: #FFFFFF; /* chassis white */
  --te-aluminum: #D4D4D4; /* matte panel surface, dividers, borders */
  --te-screen-green: #00FF66; /* OLED/display active readout */

  /* ── Cassette Futurism Extensions ── */
  --cf-amber: #FF6A00; /* phosphor CRT amber, warm readout glow */
  --cf-amber-dim: #994400; /* secondary amber, inactive state */
  --cf-cream: #F5F0E8; /* aged off-white chassis */
  --cf-beige: #C8C0B0; /* classic 1970s computer beige */
  --cf-lcd-bg: #4A5A3A; /* Pocket Operator LCD surface color */
  --cf-dark-panel: #1A1A18; /* dark instrument panel background */
}
```

### Semantic Color Mapping

The color-function mapping from TE's hardware carries directly into UI state semantics[cite:31]:

| Color    | Hex       | Semantic Role                                  |
| -------- | --------- | ---------------------------------------------- |
| Orange   | `#FF6600` | Active, recording, primary action, destructive |
| Yellow   | `#FFD700` | Caution, play, transitional state              |
| Green    | `#00FF66` | Online, ready, confirm, success                |
| Blue     | `#4488FF` | Selected, data, informational                  |
| Aluminum | `#D4D4D4` | Inactive, disabled, structural border          |

### Background Strategy

- **Light mode**: `--te-white` or `--cf-cream` chassis surfaces; `--te-aluminum` for panel dividers
- **Dark mode**: `--cf-dark-panel` (#1A1A18) as primary surface, not pure black — pure black is reserved for display/screen elements only
- **Never use gradients or transparency effects** — all fills are opaque and flat

---

## Layout & Spacing

Teenage Engineering's product design follows strict German industrial geometry (RAL-adjacent standards) — only right angles, simple rectangular forms, no organic curves[cite:31][cite:23]. The layout system on the web mirrors this constraint discipline.

### Core Principles

- **Base grid**: 4px or 8px — tight, dense layouts where information density is a deliberate feature, not a problem to solve
- **Zero border-radius**: Hard right angles on all containers, cards, buttons, and inputs — no pill buttons, no rounded cards
- **Hairline borders**: 1px solid `--te-aluminum` to define zones — never box shadows, never `border-radius`
- **No decorative whitespace**: Padding is functional clearance, not breathing room — follow instrument panel logic where every millimeter of panel space is occupied
- **Flush alignment**: Everything snaps to column grid edges; nothing floats or centers loosely

### Spacing Scale

```css
--space-1: 4px;
--space-2: 8px;
--space-3: 12px;
--space-4: 16px;
--space-5: 24px;
--space-6: 32px;
/* No values between — strict grid adherence */
```

---

## Component Patterns

### Buttons

Flat matte rectangles, no shadow, no hover glow. All corner radii zero.

```css
.btn {
  background: var(--te-aluminum);
  color: var(--te-black);
  border: 1px solid #aaa;
  border-radius: 0;
  padding: 6px 12px;
  font-family: "IBM Plex Mono", monospace;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  cursor: pointer;
  transition: none; /* snap, not slide */
}

.btn:active,
.btn.active {
  background: var(--te-orange);
  color: var(--te-black);
  border-color: var(--te-orange);
}
```

Button labels use the hardware exception: 3–4 character uppercase abbreviations where possible (`REC`, `PLAY`, `SND`, `CLR`).

### Inputs & Text Fields

```css
.input {
  background: var(--te-black);
  color: var(--cf-amber);
  border: 1px solid var(--te-aluminum);
  border-radius: 0;
  font-family: "Space Mono", monospace;
  font-size: 13px;
  padding: 6px 8px;
  caret-color: var(--cf-amber);
}

.input:focus {
  outline: 1px solid var(--te-orange);
  outline-offset: 0;
  box-shadow: none;
}
```

### Data Displays & Readouts

Simulates the phosphor glow of OLED or CRT displays — used for numeric outputs, status readouts, meters, live data:

```css
.display {
  background: #0a0a0a;
  color: var(--cf-amber);
  font-family: "Space Mono", monospace;
  font-size: 14px;
  text-shadow: 0 0 6px rgba(255, 106, 0, 0.6);
  border: 2px solid #1a1a1a;
  padding: 8px 12px;
  letter-spacing: 0.05em;
}
```

### VU Meter / Segmented Progress Bar

Never use a continuous filled bar — segment it like an LED VU meter:

```css
.meter {
  display: flex;
  gap: 2px;
}

.meter-segment {
  width: 8px;
  height: 20px;
  background: var(--te-aluminum);
}

.meter-segment.active {
  background: var(--te-screen-green);
}

.meter-segment.peak {
  background: var(--te-orange);
}
```

### Silk-Screen Labels

Mimics the low-contrast engraved or printed text on physical hardware panels:

```css
.label {
  font-family: "IBM Plex Mono", monospace;
  font-size: 9px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--te-black);
  opacity: 0.45;
  user-select: none;
}
```

### Navigation

No hamburger menus, no dropdowns. Flat horizontal label rows, lowercase, fixed-width columns — like a synthesizer function key row:

```css
nav {
  display: flex;
  gap: 0;
  border-bottom: 1px solid var(--te-aluminum);
}

nav a {
  font-family: "IBM Plex Mono", monospace;
  font-size: 11px;
  text-transform: lowercase;
  padding: 8px 16px;
  border-right: 1px solid var(--te-aluminum);
  color: var(--te-black);
  text-decoration: none;
}

nav a.active {
  background: var(--te-black);
  color: var(--te-orange);
}
```

---

## Motion & Interaction

Animation should feel mechanical, not organic. The reference model is a relay clicking or a switch toggling — instantaneous state change[cite:32].

### Rules

- **No ease-in-out curves** — these feel biological; use `linear` or `steps()` only
- **Transition duration**: 50–80ms maximum for state changes — snap, not slide
- **Blink is the primary animation**: cursor blink, LED indicator blink — always `step-end` timing
- **`steps()` easing** for any motion: gives a ratchet/mechanical feel
- **No smooth scroll** — `scroll-behavior: auto` — page jumps like a terminal redraw
- **No parallax, no float animations, no shimmer loaders** — these are antithetical to the aesthetic

```css
/* Correct: mechanical blink */
@keyframes blink {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0;
  }
}

.cursor {
  animation: blink 1s step-end infinite;
}

/* Correct: step motion */
.panel-open {
  animation: slide-in 0.1s steps(4, end);
}

/* Wrong: organic easing */
/* transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); — do not use */
```

---

## Texture & Surface Reference

Physical material properties translated to CSS behavior:

| Physical Material             | CSS Equivalent                                                               |
| ----------------------------- | ---------------------------------------------------------------------------- |
| Matte polycarbonate chassis   | Flat `background-color`, no `box-shadow`, no gloss                           |
| Brushed aluminum              | `--te-aluminum` fill with 1px `#aaa` border                                  |
| Exposed PCB (Pocket Operator) | `--cf-dark-panel` background, visible grid structure                         |
| OLED screen                   | `background: #000`, amber/green `text-shadow` glow                           |
| Rubber membrane buttons       | No border-radius, `transition: none`, slight `background` shift on `:active` |
| Silk-screened labels          | 9px uppercase mono, `opacity: 0.45`, `user-select: none`                     |

---

## Design Principles Summary

The core philosophy unifying all these decisions is **constraints as aesthetic identity**[cite:23][cite:31]. Every rule above is a constraint that replaces an arbitrary choice with a principled one:

- No border-radius because physical enclosures are machined, not molded round
- No gradients because phosphor screens and matte surfaces have no gradients
- No smooth animations because mechanical switches have no easing curves
- Lowercase by default because typographic hierarchy should come from layout, not grammar
- Information density as a feature because instrument panels don't have blank space

The result is a design language that feels designed rather than styled — every decision is traceable to a functional or material origin, which is precisely what makes Teenage Engineering products feel simultaneously minimal and deeply intentional.
