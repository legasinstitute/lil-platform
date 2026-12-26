---
id: m3-responsive-landing-page
lang: en
title: "Responsive, mobile-first (project: the landing page)"
minutes: 180
outcomes:
  - "Design mobile-first and enhance with media queries."
  - "Make type, images and layout adapt to screen size."
  - "Ship a responsive KFL landing page that looks right on a cheap phone."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Most of our customers are on phones — ship a landing page that proves it

Turn the portal front into a proper **landing page**: a hero with KFL's promise and a call-to-action button, the services grid, delivery times, and a footer. It must look excellent on a 360px Android phone first, and *better* on a laptop — not the other way round. This is your second portfolio project: a responsive marketing page.

## Concept

**Mobile-first**: write the base CSS for the small screen (one column, comfortable tap targets), then add **media queries** that *enhance* it for wider screens:

```css
/* base = mobile */
.hero h1 { font-size: 1.8rem; }
.cards { grid-template-columns: 1fr; }

@media (min-width: 720px) {        /* tablet and up */
  .hero h1 { font-size: 2.6rem; }
  .cards { grid-template-columns: repeat(auto-fit, minmax(220px,1fr)); }
}
```

Why this way round: phones are the constraint; start from the hardest case and add room as you get it. Make **images responsive** (`img { max-width:100%; height:auto; }`), give buttons and links big enough tap targets (about 44px), and use the viewport meta tag you already have. Test at real widths with DevTools' device toolbar (the phone icon).

## Watch it done

Kojo builds the hero (`<section class="hero">` with an `<h1>`, a tagline `<p>`, and a coral CTA button). He writes all base styles for mobile, checks it at 360px in the device toolbar — one clean column, readable, tappable. Then one `@media (min-width:720px)` block widens the type and switches the cards to the grid. 360px: great. 1280px: better. He never needed a second query.

## Lab

1. Build the landing page: hero with headline, tagline and a CTA button linking to your track form; then the services grid, the delivery table, and the footer.
2. Write **all** base CSS for mobile first. Open DevTools device toolbar at 360px and make it genuinely good there.
3. Add one (or at most two) `min-width` media queries to enhance for tablet/desktop.
4. Make images responsive and check tap-target sizes.
5. Commit, push, and publish on GitHub Pages. Record how it looks at 360px and 1280px.

## Your variation

Add a `prefers-reduced-motion` media query that turns off any hover transition you added, and a hover/active state on the CTA that respects it.

## Workplace note

"Mobile-first" is not a slogan in markets where most people browse on phones — it is the job. A developer who designs for 360px first and can prove the page works there ships products that actually reach customers.
