---
id: m2-how-generative-ai-writes
lang: en
title: "How generative AI writes"
minutes: 150
outcomes:
  - "Explain that a language model predicts the next piece of text."
  - "See how training text and settings (temperature) shape the output."
  - "Explain why fluent answers can still be false."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** How does it "know" things?

The chatbot told a customer we deliver on Sundays. We don't. How can something that writes so well be so wrong? Show the team what is going on inside.

## Concept

**A large language model (LLM)** is trained on a huge amount of text. During training it learns, very roughly, "after these words, which words usually come next?". When you ask a question, it **writes the answer one small piece (token) at a time**, each time picking a likely next token given everything so far.

That explains both its strengths and its weaknesses:

- It writes fluent, well-organised text, because it has seen a lot of fluent text.
- It has **no built-in way to check truth**. A sentence that sounds like the training text can be completely false. This is often called a **hallucination** (specialists also say *confabulation*, the word NIST uses in its 2024 Generative AI risk profile). In 2023 a New York lawyer filed a court brief full of cases ChatGPT had invented, complete with fake quotes and citations; the court sanctioned him. The writing was flawless. None of the cases existed.
- It only knows what was in its training text, plus anything you give it in the conversation or that a connected tool looks up.

**Temperature** is a setting that controls how adventurous the next-word choice is. Low temperature: safer, more repetitive. High temperature: more varied, more surprising, more likely to wander.

The Lab Kit includes a **tiny** language model trained on 16 sentences about KFL. It only looks at the previous word. Real LLMs look at thousands of words with billions of learned settings, but the idea, predict the next piece, is the same.

**Visual:** the step-through "One word at a time" shows the tiny model choosing each next word from its counts, and a real model doing the same with far more context.

## Watch it done

Fatmata runs `lil-check ai-bigram --show-model` and sees that after "the", the model has seen "customer", "driver", "parcel", "truck" and others. She runs `lil-check ai-bigram --seed 7 --words 30`: the text sounds like KFL ("the customer pays by mobile money") but some sentences are nonsense ("the customer signs for the customer"). Nothing in the model knows what is true; it only knows what tends to follow what.

## Lab

1. Run `lil-check ai-bigram --show-model` and read what the model learned.
2. Run `lil-check ai-bigram --seed 7 --words 30`, then the same with `--temperature 0.3` and `--temperature 2.0`. Paste all three outputs into `AI/W01/generator-notes.md`.
3. In the same file, answer: How does the model choose each word? Why can its sentences be false? What would change if it were trained on more and better text? What would still not change?
4. Run `lil-check ai-w01-m2`.

## Your variation

Ask a real AI assistant a question about KFL (which does not exist). What does it do: say it does not know, or invent an answer? What does that tell you?

## Check

Answer the questions in this Mission's check.

## Workplace note

When colleagues understand that AI predicts text rather than looks up truth, they check its answers. That one idea prevents most AI mistakes at work.
