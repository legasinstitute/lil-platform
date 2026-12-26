---
id: m3-rag-project
lang: en
title: "Project: the KFL help assistant, grounded end to end"
minutes: 180
outcomes:
  - "Assemble a full grounded assistant."
  - "Keep answers cited and in-scope."
  - "Document its limits."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Build the assistant properly

Bring W1-W4 together: a KFL help assistant that holds a conversation, retrieves from the help centre, answers only from sources with citations, refuses out-of-scope questions, and whose answers you've measured for faithfulness. This is the capstone's core, built now.

## Concept

This is integration: multi-turn chat (W1) + good prompting and structured behaviour (W2) + retrieval (W3) + grounding and faithfulness (W4). A production-minded assistant also documents what it is *not* for and where it's weak — the questions it can't answer, the topics with thin docs — because stating limits is what makes a system safe to deploy. You'll keep building on this exact system through evaluation, tools, security, serving and the capstone.

## Watch it done

Fatima runs the assistant end to end: a customer asks a multi-part question, it retrieves across several articles, gives a cited answer, and on a follow-up it keeps context. She asks something off-topic — a clean refusal. She attaches a one-page 'what this assistant can't do' note. 'This is deployable-shaped now,' she says. 'Next we prove it with evaluation.'

## Lab

1. Assemble a multi-turn, RAG-grounded KFL help assistant with citations and out-of-scope refusal.
2. Measure faithfulness on a set of questions (answers grounded in cited sources).
3. Write a one-page 'capabilities and limits' document for it.
4. Commit the assistant, the eval questions and the limits document.

## Your variation

Add a feedback command so a user can mark an answer good/bad with a reason — the start of the data you'd use to improve it.

## Workplace note

An integrated, grounded, documented assistant with known limits is a real product. You now have the thing the rest of the course hardens, measures, secures and ships.
