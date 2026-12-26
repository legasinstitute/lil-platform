---
id: m3-search-project
lang: en
title: "Project: a semantic search service for support agents"
minutes: 150
outcomes:
  - "Wrap retrieval in a clean interface."
  - "Measure retrieval quality."
  - "Handle no-good-match honestly."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Ship search the support team can use

Turn your index into a small semantic-search tool a human support agent could use: type a customer's problem, get the most relevant help-centre passages with sources — and a clear 'no good match' when nothing is relevant.

## Concept

Retrieval is a product surface, not just a function. A usable search tool: returns ranked passages with titles and sources, is fast, and — importantly — recognises when the best match is still poor (low similarity) and says 'no good match found' instead of returning irrelevant text. You measure it with a small labelled set: for known queries, is the right passage in the top-k? This recall@k number is how you'll know later whether RAG failures are retrieval's fault or the model's.

## Watch it done

Fatima builds a CLI (and a tiny web form) where an agent types a problem and sees the top 3 passages with sources and scores. For an off-topic query the top score is low, so it shows 'no relevant article — escalate'. She reports recall@3 of 0.8 on her 20-query test set and lists the misses to fix.

## Lab

1. Wrap your retrieval in a clean search interface (CLI or small web form) returning ranked, sourced passages.
2. Add a similarity threshold so poor matches return 'no good match' instead of noise.
3. Build a 20-query labelled test set and measure recall@k.
4. Report the number and list the misses; commit the tool and the eval.

## Your variation

Add query logging so you can later see what agents actually search for — real usage data is gold for improving retrieval.

## Workplace note

A search tool that is honest about poor matches and whose quality you can measure is trusted and improvable. This recall number is the diagnostic you'll lean on for the rest of the course.
