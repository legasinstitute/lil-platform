---
id: m2-cost-latency
lang: en
title: "Cost, latency, caching and model choice in production"
minutes: 150
outcomes:
  - "Measure and reduce latency and cost."
  - "Add caching and the right model per request."
  - "Set budgets and rate limits."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Make it fast and affordable

At scale, cost and latency decide whether an AI feature survives. Instrument your service, add caching for repeated questions, route easy questions to the small model and hard ones to the large, and set rate limits and a cost budget.

## Concept

Production AI lives or dies on three numbers: quality (you measure it), **latency** (how fast), and **cost** (per request × volume). Levers: **cache** answers to identical/similar questions (huge for FAQs); **model routing** — a cheap small model for easy questions, escalate to a large one only when needed (use your eval to decide the boundary); **rate limits** to protect cost and availability; **streaming** (already done) for perceived latency. You instrument first — you can't optimise what you don't measure — then apply levers and prove the saving against your quality bar.

## Watch it done

Fatima adds a cache keyed on normalised questions; repeat FAQs now return instantly at zero model cost. She routes by a quick classifier: simple → small local model, complex → larger. She sets a per-key rate limit. Latency and cost drop sharply, quality holds on the golden set. 'This is what makes the feature viable at 10,000 tickets a day,' she says.

## Lab

1. Instrument the service for per-request latency and cost.
2. Add caching for repeated/similar questions.
3. Route questions to the smallest adequate model (use your eval to set the boundary).
4. Add rate limiting and a cost budget; prove the savings at equal quality and commit.

## Your variation

Add a simple dashboard or log summary of requests, cache hit rate, cost and p95 latency — the numbers an on-call engineer watches.

## Workplace note

An AI service that's fast, cached and cost-aware scales to real traffic. The engineer who manages these numbers keeps the feature alive; the one who ignores them gets it cancelled for cost.
