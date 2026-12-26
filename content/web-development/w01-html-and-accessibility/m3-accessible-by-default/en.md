---
id: m3-accessible-by-default
lang: en
title: "Accessible by default (project: the info site)"
minutes: 180
outcomes:
  - "Check a page against WCAG basics and fix what fails."
  - "Use landmarks, alt text, labels, contrast and focus order correctly."
  - "Ship a small accessible site you can show in a portfolio."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Make it pass — this is your first shippable project

Pull your About page, form and table together into a small, polished **KFL information site** and make it genuinely accessible. Run a checker, fix every issue, and ship it. This is the first project for your portfolio: a real, accessible site built by hand. In Sierra Leone and everywhere else, accessible sites reach more customers and keep KFL on the right side of the law.

## Concept

**Accessibility** means people using keyboards, screen readers, magnification or low-vision settings can use your site. The **WCAG** standard sets the bar; the basics you must always hit:

- **Landmarks**: `<header>`, `<nav>`, `<main>` (one per page), `<footer>` so users can jump around.
- **Headings** in order (h1 then h2, never skipping) — they are the page's table of contents.
- **Text alternatives**: real `alt` on meaningful images; empty `alt=""` on decorative ones.
- **Labels** on every form control.
- **Colour contrast**: text must contrast enough with its background (aim for the WCAG AA ratio); colour is never the only way to show meaning.
- **Keyboard**: everything works with Tab/Enter, and the focus outline is visible.
- **Language**: `<html lang="en">`.

You check with your eyes and keyboard first, then a tool: the browser's built-in **Lighthouse** (Accessibility) or the **WAVE** checker.

## Watch it done

Kojo runs Lighthouse on his page: 86. It flags a missing `alt`, a heading jump (h1 to h3), and low contrast on the footer link. He adds the alt, changes the h3 to h2, darkens the footer colour, and re-runs: 100. Then he unplugs the mouse and uses the whole site with Tab and Enter to be sure the tool did not miss anything.

## Lab

1. Combine your About, form and table into a clean `index.html` with proper landmarks and in-order headings.
2. Run Lighthouse (DevTools > Lighthouse > Accessibility) or WAVE. Record your starting score.
3. Fix every issue: alt text, heading order, labels, contrast, `lang`, visible focus.
4. Do a keyboard-only pass: can you reach and use everything?
5. Re-run the checker, record the new score, and commit. Push to GitHub and, if you can, enable GitHub Pages so it has a public URL.

## Your variation

Add a "Skip to main content" link as the first focusable element that jumps to `<main>` — the single most useful accessibility feature for keyboard users.

## Workplace note

"Can you make this accessible?" is asked in almost every web job. Being the person who runs the check, reads the results and fixes them — and who tests with the keyboard, not just the tool — makes you immediately useful, and gives you a live, inspectable site to show.
