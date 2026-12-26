---
id: m2-rag-quality
lang: en
title: "Make RAG answers faithful and complete"
minutes: 150
outcomes:
  - "Diagnose RAG failure modes."
  - "Improve retrieval and prompting for faithfulness."
  - "Handle multi-passage and conflicting sources."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Fix the RAG failures

First-version RAG always has failures: right passage not retrieved, model ignores the passage, model mixes in outside knowledge, or sources conflict. Hunt your pipeline's failures and fix them — this is where RAG becomes production-grade.

## Concept

RAG fails in characteristic ways: **retrieval miss** (answer passage never reached the model — fix chunking/k/query), **grounding miss** (passage was there but the model answered from training anyway — fix the prompt, lower temperature), **incompleteness** (answer needed two passages, only one retrieved), and **conflict** (two passages disagree — the model should surface the conflict, not pick silently). You diagnose by inspecting the retrieved context for each failure, which tells you whether to fix retrieval or generation. This disciplined debugging is the real skill.

## Watch it done

Fatima collects 15 failing questions. For each she looks at what was retrieved: five were retrieval misses (she raises k and improves chunking), four were grounding misses (she strengthens the 'only from passages' instruction and drops temperature to 0), two needed two passages (she retrieves more and tells the model to combine), and one had conflicting articles (she makes the model flag the conflict). Faithfulness jumps.

## Lab

1. Collect 10-15 questions where your RAG answer is wrong or weak.
2. For each, inspect the retrieved context and classify the failure (retrieval miss / grounding miss / incompleteness / conflict).
3. Apply the right fix per class (chunking, k, prompt, temperature, conflict-handling).
4. Re-test and report the improvement; commit the fixes and the failure log.

## Your variation

Add handling for conflicting sources: the model should present both and note the disagreement rather than silently choosing one.

## Workplace note

The engineer who can read a RAG failure and say 'that's retrieval, not the model' fixes problems in minutes. The one who just re-prompts randomly never gets to production quality.
