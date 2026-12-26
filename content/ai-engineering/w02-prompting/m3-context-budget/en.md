---
id: m3-context-budget
lang: en
title: "Context engineering: spend the window wisely"
minutes: 120
outcomes:
  - "Budget tokens across system, history and data."
  - "Compress and summarise context."
  - "Measure the cost of a prompt."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Treat the context window as a budget

Context is a scarce, paid resource. Take your support bot and make its context use deliberate: measure tokens per request, trim and summarise, and show that a leaner prompt gives the same answer for less money and latency.

## Concept

Everything the model sees costs tokens — which cost money and latency, and crowd out room for the answer. **Context engineering** is deciding what earns its place: a tight system prompt, only relevant history (summarise the rest), and only the data needed for this question. You measure it: tokens in, tokens out, per request. The skill is getting the same or better output from less context — the opposite of stuffing everything in and hoping.

## Watch it done

Fatima instruments the bot to log tokens per call and cost. She replaces a 600-token rambling system prompt with a 180-token precise one, summarises old turns instead of sending them whole, and the answers are just as good at a third of the cost. 'Context is the budget you manage every single request,' she says.

## Lab

1. Instrument your bot to log input tokens, output tokens and estimated cost per request.
2. Tighten the system prompt and summarise or trim old history.
3. Compare token use and answer quality before and after on the same questions.
4. Write a short note on what you cut and what it saved; commit.

## Your variation

Add a simple 'context report' that prints, for a request, how many tokens went to system vs history vs question, so waste is visible.

## Workplace note

Engineers who treat context as a managed budget ship assistants that are fast and cheap at scale. Those who stuff the window get slow, expensive systems that still run out of room.
