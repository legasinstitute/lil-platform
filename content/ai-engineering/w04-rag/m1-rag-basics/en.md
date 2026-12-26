---
id: m1-rag-basics
lang: en
title: "RAG: ground answers in real documents"
minutes: 150
outcomes:
  - "Assemble retrieval + generation into a RAG pipeline."
  - "Ground answers with citations."
  - "Make the model say when the answer isn't in the docs."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Stop the bot inventing — ground it

Combine last week's retrieval with generation: when a customer asks a question, retrieve the relevant help-centre passages, put them in the prompt, and have the model answer **only from them**, citing sources — and say 'not covered' when the docs don't contain the answer.

## Concept

**RAG** (retrieval-augmented generation) fixes hallucination by giving the model the facts at answer time. Flow: embed the question → retrieve top-k chunks → put them in the prompt with an instruction to answer only from them and cite sources → generate. The system prompt is doing heavy lifting: 'Answer using only the passages below. If the answer isn't there, say so. Cite the source of each claim.' RAG is only as good as its retrieval (hence last week) and its grounding discipline (hence this week). Done right, every answer is traceable to a source.

## Watch it done

Fatima wires retrieval into the prompt: 'Using only these passages, answer the customer. Cite article titles. If not covered, say "I don't have that in our help centre."' She asks about customs delays — a grounded, cited answer. She asks about something not in the docs — it correctly says it's not covered. 'Now the bot can only tell the truth we gave it,' she says.

## Lab

1. Build a RAG pipeline: question → retrieve top-k → prompt the model to answer only from the passages, with citations.
2. Instruct the model to say 'not covered' when the passages don't contain the answer.
3. Test with in-scope and out-of-scope questions; confirm grounding and honest refusals.
4. Show the sources alongside each answer; commit the pipeline.

## Your variation

Add a 'show the retrieved passages' debug mode so you can see exactly what the model was given for any answer.

## Workplace note

A RAG assistant that answers only from sources and cites them is the difference between a toy and something a company can put in front of customers. Traceability is trust.
