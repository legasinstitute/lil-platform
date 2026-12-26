---
id: m3-approach-project
lang: en
title: "Project: an approach recommendation for a KFL need"
minutes: 150
outcomes:
  - "Evaluate approaches for one real need."
  - "Recommend with evidence and cost."
  - "Communicate the trade-offs."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Advise KFL with evidence

Take one concrete KFL need (e.g. consistent house-tone replies) and produce a professional recommendation: compare the viable approaches on quality, cost, latency and maintenance using your eval, and tell KFL what to build and why — the kind of memo a lead AI engineer writes.

## Concept

This integrates W5 (evaluation) and W9 (approaches): for one real need, you run the realistic contenders (good prompt vs RAG vs small fine-tune, as applicable) through your eval, gather quality/cost/latency/maintenance, and write a recommendation memo. The value is in the honesty: the cheapest approach that meets the measured bar wins, and you say what you'd revisit if the need changes. This is applied AI engineering judgement, backed by evidence, communicated for a decision.

## Watch it done

Fatima takes 'house-tone replies', evaluates a strong prompt vs her LoRA fine-tune, tabulates quality/cost/latency/maintenance, and recommends the prompt for now (meets the bar, far cheaper to maintain), with a trigger to reconsider fine-tuning if reply volume and format-strictness rise. Clear, evidenced, decision-ready.

## Lab

1. Choose one real KFL need and the realistic approaches to compare.
2. Evaluate them on quality, cost, latency and maintenance using your harness.
3. Write a recommendation memo with a table, a clear call, and a revisit trigger.
4. Commit the evaluation and the memo.

## Your variation

Add a short risk note: what could go wrong with your recommended approach, and how you'd detect it.

## Workplace note

A clear, evidence-based approach recommendation is the deliverable that makes an AI engineer a trusted advisor to the business. It's prompting, RAG, evaluation and judgement, all brought to bear on a real decision.
