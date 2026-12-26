---
id: m1-make-it-fast
lang: en
title: "Make it fast"
minutes: 180
outcomes:
  - "Measure front-end performance with real metrics."
  - "Reduce bundle size, image weight and slow queries."
  - "Prove a before/after improvement."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** The portal is slow on a cheap phone on 3G

Most of our customers are on mid-range Android phones and patchy networks. A portal that is snappy on your laptop can be painfully slow for them. **Measure** it honestly on a throttled connection, find the worst offenders, fix them, and prove the improvement with numbers.

## Concept

Measure before you optimise. **Core Web Vitals** are the metrics that matter: **LCP** (how fast the main content shows), **CLS** (how much the layout jumps), **INP** (how responsive it feels). Measure with **Lighthouse** (DevTools) on a **throttled** profile (Slow 4G, 4x CPU) — not your fast laptop.

Common wins, biggest first:

- **Images**: compress them, serve the right size, use modern formats (WebP/AVIF), add `loading="lazy"`, set width/height to stop layout shift.
- **JavaScript bundle**: ship less. Check the Vite build output size; **code-split** routes so each page loads only what it needs; drop unused libraries.
- **Network**: enable gzip/brotli (your host usually does), cache static assets, avoid waterfalls of requests.
- **Database**: slow pages are often slow **queries** — add an **index** on columns you filter/join on (`CREATE INDEX ON parcels (customer_id)`), and avoid fetching thousands of rows (paginate).
- **Render**: avoid unnecessary React re-renders; don't block the main thread.

Fix the biggest cost first; re-measure after each change.

## Watch it done

Kojo runs Lighthouse throttled: LCP 5.2s, a 900KB JS bundle, a 1.3MB hero image, and a parcel list query doing a full table scan. He compresses the hero to 80KB WebP (LCP drops), code-splits the routes (bundle halves), adds an index on `customer_id` (the list query goes from 400ms to 6ms), and paginates the list. Re-measure: LCP 1.9s, bundle 420KB. Numbers, not vibes.

## Lab

1. Run Lighthouse on the deployed portal with Slow-4G + CPU throttling. Record LCP, CLS, INP, bundle size and the slowest API call.
2. Make at least three improvements across the stack: an image fix, a bundle fix (e.g. route code-splitting), and a database index (and/or pagination) on a real slow query (check with `EXPLAIN ANALYZE`).
3. Re-measure. Record before/after for each metric you moved.
4. Write a short `PERF.md` with the numbers and what you changed. Commit.

## Your variation

Add `EXPLAIN ANALYZE` output for one query before and after adding its index to `PERF.md`, showing the plan change from a sequential scan to an index scan.

## Workplace note

"Measure, fix the biggest cost, measure again" is how performance is actually done — and in markets dominated by cheap phones and slow networks, it is the difference between a product people use and one they abandon. Backing every change with a before/after number is what makes the work credible.
