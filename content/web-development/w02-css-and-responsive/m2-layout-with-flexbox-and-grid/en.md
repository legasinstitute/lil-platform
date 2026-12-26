---
id: m2-layout-with-flexbox-and-grid
lang: en
title: "Layout with Flexbox and Grid"
minutes: 150
outcomes:
  - "Lay out a row of items with Flexbox."
  - "Build a responsive card grid with CSS Grid."
  - "Choose Flexbox vs Grid for a given layout."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** A services section that lays out properly

Add a "Our services" section to the portal: four cards (Track, Pay, Prices, Help), each with a heading and a line of text. They must sit in a neat row on a laptop and stack sensibly on smaller screens. Use modern CSS layout — Flexbox and Grid — not floats or tables.

## Concept

Two layout systems, both built for this:

**Flexbox** lays items in one direction (a row or a column). Put `display:flex` on a container:

```css
.toolbar { display:flex; gap:1rem; align-items:center; justify-content:space-between; }
```

`gap` spaces children; `align-items` aligns across the row; `justify-content` spreads them along it. Great for navbars, toolbars, a label next to a control.

**Grid** lays items in two dimensions (rows *and* columns). For a responsive card grid:

```css
.cards { display:grid; gap:1rem; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
```

`auto-fit` + `minmax` means: fit as many 220px-plus columns as the width allows, and let them grow equally — so the grid reflows from four columns to two to one as the screen narrows, **with no media query**.

Rule of thumb: **one direction → Flexbox; a true grid → Grid.**

## Watch it done

Kojo wraps four `<article class="card">` elements in `<div class="cards">`, applies the Grid rule above, and styles `.card` (padding, border, `border-radius`, the paper background, a soft shadow). On a wide window: four cards. He drags the window narrow: they become two, then one, smoothly, because of `auto-fit`/`minmax`.

## Lab

1. Add an "Our services" section with four `<article class="card">` items, each a heading and a sentence.
2. Make `.cards` a responsive grid with `auto-fit` + `minmax`. Style the cards.
3. Make your top `<nav>` a Flexbox row with `gap` and `justify-content:space-between`.
4. Resize the browser from wide to phone-width and watch it reflow. Commit.

## Your variation

Give one "featured" card `grid-column: span 2` on wide screens so it is twice as wide, and confirm it still collapses gracefully when narrow.

## Workplace note

Flexbox and Grid replaced a decade of layout hacks. Knowing which to reach for — and getting a responsive grid from `auto-fit`/`minmax` without a single media query — is exactly the fluency teams expect now.
