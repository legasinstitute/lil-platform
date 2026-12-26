---
id: m1-build-and-ship
lang: en
title: "Capstone part 1: build, test, secure, deploy"
minutes: 420
outcomes:
  - "Integrate the whole course into one deployed application."
  - "Meet a definition of done: tested, secured, monitored, deployed."
  - "Ship a complete full-stack product."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Ship the portal — the whole thing

This is it. Take everything from thirty-one weeks and ship the complete **KFL customer portal**: customers register and log in, track their parcels, see history, get prices, and contact support — on a responsive, accessible front-end, backed by your API and PostgreSQL, tested, secured, containerised, deployed through CI/CD, and monitored. This is the project at the centre of your portfolio.

## Concept

A capstone is judged against a **definition of done**, not a feature list. The portal must:

- **Work**: register, log in, track a parcel, view its history, see prices, contact support — the real flows, end to end.
- **Be accessible and responsive**: passes an accessibility check; usable on a 360px phone (weeks 1-2).
- **Be a real stack**: React front-end, Node/Express API, PostgreSQL with a sound schema and parameterised queries (weeks 5-7).
- **Be secure**: hashed passwords, secure sessions, server-side authorisation, security headers, no secrets in the repo, clean `npm audit` (week 8).
- **Be tested**: unit, API and at least one E2E test for a critical flow, all behind `npm test` (week 9).
- **Be typed**: TypeScript across the stack with a shared `Parcel` type (week 10).
- **Be shippable**: containerised, a CI pipeline that runs checks and gates merges, deployed to a public URL (week 11).
- **Be observable and fast**: structured logs, health/ready endpoints, measured Core Web Vitals, key queries indexed (weeks 12).
- **Be honest about AI**: any AI-assisted code reviewed, tested and noted (week 13).

Plan first: list the flows, cut anything that does not fit the time, and build the smallest version that is genuinely done rather than a big version that is half-working.

## Watch it done

Kojo does not watch this one — you build it. Start from your existing portal repo; this capstone is the integration and finishing of everything you have already built piece by piece.

## Lab

1. Plan: write the flows you will ship and your definition of done. Cut scope to fit the week.
2. Integrate your front-end, API and database into one deployed, working portal covering the core flows.
3. Run the full checklist: accessibility, responsiveness, security pass, tests green, types clean, CI green, deployed, logging + health, performance measured.
4. Deploy to a public URL. Tag a release. Make sure `main` is green in CI.
5. Commit everything; put the live URL and a feature list in the README.

## Your variation

Add one feature of your own that is not in the brief (notifications, a simple admin view, a dark mode) — something that makes the portal *yours* and gives you something distinctive to talk about.

## Workplace note

A deployed, tested, secured, monitored full-stack application that you built and can explain end to end is the single strongest thing a junior developer can show. This is not a course exercise any more — it is a product, and proof you can do the job.
