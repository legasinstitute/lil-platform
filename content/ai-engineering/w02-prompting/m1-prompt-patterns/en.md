---
id: m1-prompt-patterns
lang: en
title: "Prompt patterns that actually work"
minutes: 120
outcomes:
  - "Apply role, instruction, example and format patterns."
  - "Use few-shot examples well."
  - "Write prompts that are testable."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Make the model do what you need, reliably

Collect the prompt patterns that reliably improve output — clear role, explicit instructions, good examples, requested format, step-by-step where it helps — and build a small, documented prompt library for KFL support tasks.

## Concept

Prompt engineering is not magic words; it is clear specification. The reliable levers: **role** ('you are KFL support'), **explicit instructions** (what to do and not do), **few-shot examples** (show 2-3 ideal input→output pairs), **output format** (ask for exactly the shape you'll parse), and for reasoning tasks, asking the model to work step by step. Vague prompts give vague, inconsistent output; specific prompts are testable. Every prompt you write should be something you can check an output against.

## Watch it done

Fatima rewrites a weak prompt ('answer the customer') into a specific one: role, three rules, two worked examples, and 'reply in 3 sentences, polite, no promises about dates'. The output goes from erratic to consistent. She saves each prompt as a file with a comment on what it's for.

## Lab

1. Pick three KFL support tasks (e.g. categorise a ticket, draft a reply, extract the order number).
2. For each, write a prompt using role + instructions + few-shot examples + requested format.
3. Test each prompt on several inputs; refine until output is consistent.
4. Save them as a documented prompt library (one file per prompt) and commit.

## Your variation

Add a 'before/after' for one prompt showing a weak version and your improved version, with a note on what changed and why.

## Workplace note

A documented, tested prompt library is reusable engineering, not one-off guesswork. Teams that version their prompts can improve them safely; teams that paste magic strings cannot.
