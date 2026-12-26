---
id: m2-present-and-defend
lang: en
title: "Capstone part 2: present and defend"
minutes: 180
outcomes:
  - "Write a clear project README and architecture note."
  - "Record a short demo of the working product."
  - "Explain and defend your technical decisions."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Now convince me — and a future employer

A shipped product you cannot explain is only half the value. Write up the portal, record a short demo, and defend your key decisions the way you would in a job interview or a tutor review. This is what turns the project into something that gets you hired.

## Concept

Three deliverables that make a project legible to others:

- **README**: what the portal is, the live URL, how to run it locally, the stack, the main features, and the definition-of-done status. The first thing anyone (including an interviewer) reads.
- **Architecture note** (`ARCHITECTURE.md`): a short diagram or description — front-end, API, database, how a request flows, where auth and validation happen, where secrets live. One page.
- **Demo**: a 3-5 minute screen recording (OBS from your setup) walking through the real flows on the live site: register, log in, track, history, prices. Show it working; do not read code.

Then be ready to **defend decisions**: why React, why PostgreSQL, why parameterised queries, how you kept customer data safe, what you would do with more time. Interviewers care less about the stack you picked than whether you understand the trade-offs.

## Watch it done

Kojo records a 4-minute demo on the live URL, writes a one-page `ARCHITECTURE.md` with a request-flow description, and polishes the README with the live link, run steps and feature list. In a mock review he answers "how do you stop one customer reading another's parcels?" (server-side ownership check), "how are passwords stored?" (bcrypt hash), and "what would you improve?" (add pagination everywhere, more E2E tests) — clearly and honestly.

## Lab

1. Finish the README: live URL, stack, features, how to run locally, definition-of-done status.
2. Write `ARCHITECTURE.md`: the components, how a request flows, where auth/validation/secrets sit (a diagram is a plus).
3. Record a 3-5 minute demo of the real flows on the live site; link it from the README.
4. Prepare answers to five likely questions about your decisions (security, data model, testing, performance, trade-offs). Commit everything.

## Your variation

Write a short "what I'd do next" section: the top three things you would add or improve with another month, with a sentence of reasoning each — it shows maturity and self-awareness.

## Workplace note

The developers who get hired are not always the ones with the fanciest code — they are the ones who can show a working product, explain how it is built, and talk honestly about its trade-offs. A clear README, a one-page architecture note, a short demo, and confident answers are the package that gets you the interview and then the offer.
