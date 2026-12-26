---
id: m2-run-local-ollama
lang: en
title: "Run an open-weight model locally with Ollama"
minutes: 120
outcomes:
  - "Install and run a model with Ollama."
  - "Call a model from Python."
  - "Compare small vs larger models on the same task."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Get a model running on your own machine

We will not depend on one paid API. Install Ollama, pull a small open-weight model, and write a Python script that sends it a KFL support question and prints the answer. Get it working on your own machine, offline.

## Concept

**Ollama** runs open-weight models (Llama, Mistral, Qwen, Phi) locally with one command. This matters: no per-call cost, no data leaving the machine, works offline, and it teaches you that 'the model' is just a program you call.

You call it over a local HTTP API (or the `ollama` Python client). You send messages (a system message + the user's question) and read back the completion. Smaller models are faster and cheaper but weaker; part of AI engineering is choosing the smallest model that is good enough for the job — you will measure this, not guess.

## Watch it done

Fatima runs `ollama pull llama3.2` then `ollama run llama3.2`. She writes a 15-line Python script that posts a support question and prints the reply. Then she pulls a larger model and runs the same question — slower, better-worded, but for a simple FAQ the small one was fine. 'Default to the smallest model that passes your eval,' she says. 'We'll build that eval soon.'

## Lab

1. Install Ollama and pull a small open-weight model (pin the tag).
2. Write a Python script that sends a system prompt + a KFL support question and prints the reply.
3. Pull one larger model; run the same three questions through both and note speed and quality differences.
4. Commit the script and a short comparison note.

## Your variation

Make the script read the question from the command line and loop so you can chat with it. Keep it under 40 lines.

## Workplace note

Being able to run a model locally means you can prototype, test and demo with zero cost and zero data-privacy risk — and you understand that a hosted API is the same thing behind a URL.
