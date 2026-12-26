---
id: m3-chat-loop-project
lang: en
title: "Project: a grounded local support bot (first version)"
minutes: 150
outcomes:
  - "Build a multi-turn chat script."
  - "Keep conversation history within the context budget."
  - "Make the bot refuse when it doesn't know."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Build the first real thing

Build a command-line KFL support bot on your local model: multi-turn, keeps history, has a strong system prompt, and — crucially — says 'I don't have that information' instead of inventing shipment details. This is version zero of the capstone.

## Concept

A chat bot is a loop: keep a list of messages, append the user's turn, call the model, append the reply, repeat. Two engineering concerns appear immediately: **history grows** and will overflow the context window (you must trim or summarise old turns), and **the model will invent facts** unless the system prompt forbids it and you give it nothing to invent from yet. For now, the honest behaviour is to refuse questions it can't answer — next week you'll give it real documents to answer from.

## Watch it done

Fatima writes the loop, caps history to the last N turns, and writes a system prompt: 'You are KFL support. If you do not have the information, say so and offer to escalate. Never invent tracking numbers, dates or prices.' She asks for a specific shipment status; the bot correctly refuses and offers to escalate. 'A bot that knows what it doesn't know is already better than most,' she says.

## Lab

1. Build a CLI chat loop on your local model with a KFL support system prompt.
2. Keep conversation history but cap it to a token/turn budget so it never overflows.
3. Make the bot explicitly refuse and offer escalation when it lacks the information.
4. Test with questions it cannot answer and confirm it refuses rather than inventing; commit it.

## Your variation

Add a `/reset` command and a token counter that warns when history is getting large. Keep the code clean and commented.

## Workplace note

A support bot that refuses gracefully and never fabricates is trusted. This refusal discipline is the backbone of every safe assistant you will build.
