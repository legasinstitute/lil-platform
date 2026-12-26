---
id: m1-what-is-an-llm
lang: en
title: "How an LLM actually works: tokens, context, sampling"
minutes: 90
outcomes:
  - "Explain tokens, context window and next-token prediction."
  - "Describe what temperature and top-p do."
  - "Reason about why models hallucinate."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Learn what you are actually building on

Before you build anything, you need an honest mental model of what a language model is and is not. Write a one-page explainer, in your own words, that a non-technical KFL manager could understand. No hype, no mysticism.

## Concept

A large language model predicts the next **token** (a word-piece) given the tokens so far. It has no database of facts and no memory between calls — everything it 'knows' for a request is the text you put in its **context window** plus patterns learned in training.

Key ideas: tokens are not words (count them with a tokenizer); the context window is finite (everything — system prompt, history, retrieved docs — competes for it); **temperature** and **top-p** control how random sampling is; a model will produce fluent, confident text whether or not it is true, which is why **hallucination** is the default failure mode, not a bug you can prompt away.

## Watch it done

Fatima opens a tokenizer, pastes a KFL support email, and shows that 'Freetown' is two tokens while a rare tracking code is seven. She sets temperature to 0 and the same prompt gives the same answer; at 1.0 it varies. She asks the model a question about a shipment it was never told about — it invents a plausible, wrong answer. 'That,' she says, 'is the thing we spend this whole course defending against.'

## Lab

1. Install a tokenizer (tiktoken) and count tokens for several real KFL-style messages.
2. Write a one-page explainer of tokens, context window, next-token prediction, temperature/top-p and hallucination, for a non-technical reader.
3. Include one concrete example of each idea from your own experiments.
4. Commit the explainer and a short notebook showing your token counts.

## Your variation

Add a short section: 'Three things people wrongly believe LLMs can do' with a one-line correction for each, grounded in what you learned.

## Workplace note

Engineers who understand that a model is a next-token predictor with a finite context — not an oracle — build systems that check their work. Those who don't ship confident nonsense to customers.
