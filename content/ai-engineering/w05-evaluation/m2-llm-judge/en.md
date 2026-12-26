---
id: m2-llm-judge
lang: en
title: "LLM-as-judge and automated evaluation"
minutes: 150
outcomes:
  - "Use a model to grade outputs against criteria."
  - "Validate the judge against human labels."
  - "Automate regression testing."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Scale evaluation without grading by hand

Grading 30 answers by hand is fine; grading 3000 after every change is not. Build an **LLM-as-judge** that scores answers against your criteria automatically — and, crucially, check that the judge agrees with you before you trust it.

## Concept

**LLM-as-judge** uses a model to grade outputs against a rubric (faithfulness, relevance, tone), returning a structured verdict. It scales evaluation to every change. The catch: a judge can be wrong or biased, so you **validate it** against human labels on a sample — if it agrees with you ~most of the time, you can trust it for regression testing; if not, fix the rubric. Judges are strict, specific prompts (reuse W2 skills) returning structured scores (reuse W2 JSON skills). This turns evaluation into an automated test suite you run like unit tests.

## Watch it done

Fatima writes a judge prompt that scores each answer 1-5 on faithfulness and tone with a reason, as JSON. She has it grade her 30 golden answers, compares to her own grades, and finds 85% agreement — good enough. Now she runs the judge automatically after every prompt or retrieval change and watches the score move.

## Lab

1. Write an LLM-as-judge that scores assistant answers against your criteria, returning structured JSON with reasons.
2. Validate the judge: compare its scores to your own human grades on the golden set and report agreement.
3. Refine the judge rubric until agreement is acceptable.
4. Wire it into a script you can run as a regression test after any change; commit it.

## Your variation

Add cost/latency to the eval report so you track quality, speed and cost together — the three numbers that decide production choices.

## Workplace note

Automated, validated evaluation lets a team change prompts, models and retrieval safely and often. It is the CI for AI systems — without it, every change is a gamble.
