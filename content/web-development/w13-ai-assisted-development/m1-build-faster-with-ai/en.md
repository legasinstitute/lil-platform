---
id: m1-build-faster-with-ai
lang: en
title: "Build faster with AI — and own every line"
minutes: 180
outcomes:
  - "Use an AI assistant to scaffold and explain code."
  - "Review, test and correct AI-generated code before using it."
  - "Avoid the security and licensing traps of AI code."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Use AI the way our team does

AI coding assistants make you faster — and dangerous if you trust them blindly. Use one to add a real feature to the portal (a parcel-history view), but treat every suggestion as a draft from a confident junior: read it, test it, and fix what is wrong. You already learned the mindset in AI for Everyone; now apply it as a developer.

## Concept

AI assistants predict likely code; they do not know your codebase, your security rules, or whether their answer is correct. They are excellent for **scaffolding**, **boilerplate**, **explaining** unfamiliar code, and **first drafts of tests** — and they routinely produce code that looks right and is subtly wrong.

Rules that keep AI a help, not a liability:

- **Read and understand every line** before you commit it. If you cannot explain it, you cannot own it — do not ship it.
- **Test it.** AI code passes "looks right"; your tests decide if it works. Write/keep tests around AI-generated code.
- **Check security.** AI happily writes string-built SQL, `innerHTML` with user input, missing auth checks. Apply your week-8 review to AI code especially.
- **Never paste secrets or customer data** into an assistant.
- **Mind licensing and privacy**: AI may emit code resembling licensed sources; keep your project's licence clean and do not paste proprietary code in.
- **Keep the prompt and your changes.** Note what you asked and what you changed — disclosure your team may require.

## Watch it done

Kojo asks the assistant for a `GET /parcels/:id/history` endpoint and a React timeline component. The endpoint it returns builds SQL by string concatenation — he rewrites it to a parameterised query. The component uses `dangerouslySetInnerHTML` for a note — he switches to plain text. He writes two tests; one fails on an edge the AI missed; he fixes the logic. The feature ships — faster than by hand, but every line reviewed, tested and secured.

## Lab

1. Use an AI assistant you are allowed to use to draft a new portal feature (e.g. parcel history: an endpoint + a React view). Keep your prompts.
2. Review every line: find and fix at least one correctness issue and one security issue in the generated code (or state honestly if there were none, with evidence you checked).
3. Write tests around the feature; make them pass.
4. Write `AI-NOTES.md`: what you asked, what you changed and why, and your security check. Commit the feature, tests and notes.

## Your variation

Ask the assistant to explain a part of your own codebase you are unsure about; verify its explanation against the code and note one thing it got wrong or imprecise.

## Workplace note

Teams expect you to use AI — and to be fully accountable for the result. The developer who ships AI-assisted features that are read, tested and secured is far more valuable (and safer) than one who pastes and prays. Owning every line is the whole skill.
