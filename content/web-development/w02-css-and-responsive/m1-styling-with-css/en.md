---
id: m1-styling-with-css
lang: en
title: "Styling with CSS"
minutes: 150
outcomes:
  - "Connect a stylesheet and target elements with selectors."
  - "Control colour, type, spacing and the box model."
  - "Apply a simple brand (colour and type) consistently with variables."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Give the portal KFL's look

Your info site works but it is black Times New Roman on white — it looks like 1996. Style it with CSS to match KFL's brand: teal and coral on a warm off-white, a clean sans-serif, and comfortable spacing. Do it with a real stylesheet and CSS variables so the whole site changes from one place.

## Concept

**CSS** (Cascading Style Sheets) decides how HTML looks. Put it in a file `styles.css` and link it in `<head>`: `<link rel="stylesheet" href="styles.css">`.

A rule is a **selector** plus **declarations**:

```css
h1 { color: #17857c; font-size: 2rem; }           /* element selector */
.card { padding: 16px; }                            /* class selector  */
#banner { background: #f4ece0; }                    /* id selector     */
```

Add `class="card"` in the HTML to target with `.card`. The **box model**: every element is content wrapped in `padding`, then `border`, then `margin`. **Units**: `rem` scales with the user's font size (use it for type and spacing), `%` and `fr` for layout, `px` for hairlines.

**CSS variables** hold brand values in one place:

```css
:root { --teal:#2bb3a8; --coral:#ff7a5c; --paper:#f4ece0; --ink:#1d1a16; }
body { background: var(--paper); color: var(--ink); font-family: system-ui, sans-serif; }
```

The **cascade**: when rules conflict, the more specific selector wins, then the later one. Keep specificity low (prefer classes) to stay sane.

## Watch it done

Kojo links `styles.css`, sets `:root` brand variables, styles `body` (paper background, ink text, system sans-serif, `line-height:1.5`, a `max-width` with `margin:auto` so text is not full-width), makes `h1`/`h2` teal, and gives the contact link a coral colour with a visible `:focus` outline. One file, whole site restyled.

## Lab

1. Create `styles.css`, link it, and add a `:root` block with four brand variables.
2. Style `body`: brand background and text, a readable sans-serif, `line-height:1.5`, and a centred column (`max-width: 70ch; margin: 0 auto; padding: 0 1rem`).
3. Style headings, links and the table (borders, padding, a header-row background). Keep a visible `:focus` outline.
4. Commit.

## Your variation

Add a dark-on-light "button" style class for your submit button using padding, `border-radius`, the coral background and a hover state — reused later for all buttons.

## Workplace note

A consistent look driven by a handful of variables is how real design systems work. Developers who keep styling centralised and specificity low write CSS their teammates can actually maintain.
