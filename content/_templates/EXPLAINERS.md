# Explainers — the LIL standard

An explainer is a **self-contained, interactive HTML page** (`explainer.html`) that teaches one idea
by letting the learner *do* something, not watch a blob. It is the premium standard for LIL; it is
free, accessible, embeddable, works offline, and is entirely ours (no AI-video credits, no CDN
dependency).

Put one in a module as `explainer.html` when a concept is clearer when you can step through or poke at
it. Most modules don't need one — a sharp worked example in `en.md` plus a hands-on `task.yaml` is
often enough.

## What a good explainer has
- **One idea.** A learner finishes able to *do* the thing (read a URL, trace a packet, size a budget).
- **Interactive, not passive.** Step controls, a "now you try" with instant feedback, or a thing to
  manipulate. The password-strength explainer
  (`online-safety/w01-accounts/m1-how-passwords-are-stolen/explainer.html`) is the reference build.
- **Branded — the flat-illustrated house style (the law).** Warm paper background (`#f4ece0`) with a
  faint grid; **bold near-black sticker outlines** (`stroke #1d1a16`, ~2.5px) on every shape; flat
  brand fills (teal / coral / sand / gold / slate — no gradients, no dark glossy 3-D); little
  **labelled figures and objects** each sitting on a soft shadow with an outlined label pill under it;
  outlined **metric tiles**, a numbered **step rail**, and a **YOU'LL LEARN** checklist that ticks as
  you go. Fraunces headings, Atkinson Hyperlegible body, JetBrains Mono for labels/metrics/code. Chunky
  outlined buttons with a hard offset shadow. Clean, lots of air. This is the look to match everywhere.
- **Accessible.** `<html lang>`, keyboard support, `aria-live` on anything that updates, and a
  `@media (prefers-reduced-motion:reduce)` rule. Colour is never the only signal.
- **Self-contained.** One file. Inline CSS/JS. No external scripts; system-font stack (name the brand
  fonts, fall back gracefully). Under ~500 KB.
- Starts with `<!DOCTYPE html>`, has a `<meta name="claude:search">` description, closes `</html>`.

## Start from the scaffold

Copy `content/_templates/explainer-starter.html` — it carries the full house-style chrome (header,
metric tiles, scene SVG, step rail, narration, YOU'LL-LEARN checklist, keyboard + autoplay +
reduced-motion). Fill in the four marked spots: the `<head>` title/description, the header, the SVG
scene, and the `steps` array + metrics. Don't rebuild the chrome; swap only the scene and the content.

**Scene building blocks** (copy from the reference build): an outlined **figure** on a shadow with a
label pill (defender vs. attacker, a user, a clerk); outlined **objects** (a locked box, a server
rack, a phone, a file, a key); a **label pill** (`<rect class="o2">` + mono text) under each; a
**flow/guess beam** (animated `<circle>` on an `<animateMotion>` path) for anything moving between two
things; and the **metric tiles** driven by real numbers from `render()`. Give dynamic parts `id`s and
update them per step — never hard-code a frame.

## Patterns to reuse (grow this library)
- **Reveal-and-read** — break a string into tappable chips, highlight the part that matters, let them
  try it (URLs, log lines, commands, file paths).
- **Step-through** — prev/next with a diagram that changes per step (a process, a request lifecycle).
- **Labelled diagram** — hover/tap parts of a system to learn each piece.
- **Compare** — two columns a learner toggles (good vs. bad config, before/after).
- **Decision tree / terminal walkthrough** — click a path, see what happens.

`validate_content.py` checks `explainer.html` for the structural and accessibility basics above.

> Real-3D explainers (`explainer.yaml` + the three.js player) remain available for the rare case where
> genuine 3D with real models helps, but interactive HTML is the default. Do not ship primitive-box
> 3D as a teaching explainer.
