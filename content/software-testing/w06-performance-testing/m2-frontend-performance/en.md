---
id: m2-frontend-performance
lang: en
title: "Front-end performance testing"
minutes: 180
outcomes:
  - "Measure page load and responsiveness."
  - "Test performance on slow devices and networks."
  - "Set and check performance budgets."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** It's slow on a cheap phone on 3G

Load testing covers the server; customers feel the **front-end**. Measure how fast the portal loads and responds on a slow phone and a weak network — the conditions most of our users face — and check it against a performance budget. Numbers, not "feels slow".

## Concept

Front-end performance is measured with **Core Web Vitals**: **LCP** (largest content paint — load), **CLS** (layout shift — stability), **INP** (interaction responsiveness). Measure with **Lighthouse** (one run, lab conditions) under **throttling** (Slow 4G, 4x CPU) so you see the cheap-phone experience, not your fast laptop.

A **performance budget** is a threshold you test against: e.g. "LCP < 2.5s on Slow 4G, JS bundle < 300KB". A test fails if the page breaks the budget — turning performance into a checkable requirement, not a vibe. You can automate Lighthouse (Lighthouse CI) to run on every change and fail the build if the budget is broken.

Report the numbers and tie regressions to causes (big images, heavy JS, blocking requests) — the fixes are the Web Dev performance week's; your job is to measure, set the budget, and catch regressions.

## Watch it done

Patrick runs Lighthouse on the portal under Slow-4G + 4x CPU: LCP 4.8s, bundle 820KB — both over a sensible budget (LCP < 2.5s, bundle < 300KB). He records it, sets the budget, and files the regression. He wires Lighthouse CI so a future change that pushes LCP over budget fails the build. Measured, budgeted, guarded.

## Lab

1. Measure the portal with Lighthouse under throttling (Slow 4G, 4x CPU). Record LCP, CLS, INP and bundle size.
2. Set a **performance budget** (sensible thresholds for your audience) and state which metrics pass or fail it.
3. Automate the check (Lighthouse CI) or describe how it would gate the build. Report findings in `FRONTEND-PERF.md`. Commit.

## Your variation

Measure one key page before and after a single improvement you make (e.g. compressing the hero image) and show the metric move — proving the budget check would catch a regression and a fix.

## Workplace note

Testing front-end performance against a budget on throttled conditions is how a team keeps an app usable for people on cheap phones and slow networks — exactly our users. A tester who turns "it feels slow" into a measured, budgeted, automatically-checked requirement protects the real user experience.
