---
id: m1-ai-around-you
lang: en
title: "AI around you"
minutes: 120
outcomes:
  - "Tell rule-based software, machine learning and generative AI apart."
  - "Judge which office tasks suit AI and which do not."
  - "Explain why a person stays responsible for decisions."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura, Office Manager (Freetown)
**Subject:** Is it AI or not?

Everyone says "AI" for everything now: the printer, the phone keyboard, the chatbot. Before we buy anything or write any rules, I need the team to know what we are actually talking about. Sort out the examples I collected, and tell me which jobs we should and should not hand to AI.

## Concept

**Three kinds of "smart" software**

| Kind | How it decides | Example |
|---|---|---|
| Rule-based | a person wrote the rules: if this, then that | a form that rejects a phone number with letters |
| Machine learning (ML) | it learned patterns from many past examples | a spam filter trained on millions of emails |
| Generative AI | an ML model that produces new text, images or sound | a chatbot that writes a reply to any question |

**Artificial intelligence (AI)** is the broad name for computer systems that do tasks we used to think needed human judgement. Most of today's AI is **machine learning**: instead of being given rules, the system is shown lots of examples and finds patterns. **Generative AI** is the newest kind: large models trained on huge amounts of text or images that can create new content.

**What AI is good at**: drafts, summaries, ideas, rewording, translation for a first check, spotting patterns in large data.
**What it is bad at**: being sure of facts, knowing recent or private information it was never shown, taking responsibility, and decisions that affect people's lives or money without a person checking.

**A useful rule**: AI can **draft and suggest**; a person **checks and decides**. The more a mistake would cost (money, health, someone's job, the law), the more checking is needed, and some decisions should never be handed over. This is not just good sense: regulators now expect it. Since February 2025 the EU's AI Act requires organisations to make sure staff who use AI are trained to use it properly, and frameworks like the US NIST AI Risk Management Framework are built around the idea that a named person stays accountable for an AI-informed decision.

**Visual:** the diagram "Three kinds of smart software" shows rules written by people, patterns learned from data, and new content generated from learned patterns, with one KFL example each.

## Watch it done

Fatmata reads "a bank system that blocks a card after three wrong PINs". Nobody trained it on examples; a person wrote the rule "after 3 failures, block". Rule-based. "A tool that estimates delivery delays from two years of past trips and weather": it learned from examples. Machine learning. "Decide alone whether to fire a driver after a complaint": a decision about someone's job, with no chance for the driver to explain. Poor fit for AI.

## Lab

1. Run `lil-check seed ai-w01`. Open `AI/W01/systems.csv` and `AI/W01/tasks.csv`.
2. In `AI/W01/systems-classified.csv` (columns `id,type,reason`), classify each of the 15 systems as `rule_based`, `machine_learning` or `generative_ai`, with a one-line reason.
3. In `AI/W01/tasks-fit.csv` (columns `id,fit,reason`), mark each of the 10 tasks `good` or `poor` for AI, with a reason.
4. Run `lil-check ai-w01-m1`.

## Your variation

Find three things on your own phone or computer that use AI. For each, say which kind it is and one mistake it has made for you.

## Check

Answer the questions in this Mission's check.

## Workplace note

Knowing exactly what a tool does is the first step in using it safely. People who can explain AI plainly to colleagues are in demand in every office.
