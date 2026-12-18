---
id: m3-where-ai-goes-wrong
lang: en
title: "Where AI goes wrong"
minutes: 150
outcomes:
  - "Check AI answers against a trusted source."
  - "Name the kind of error: made-up fact, wrong reasoning, or not in the sources."
  - "Record evidence for every judgement."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** Ten answers from the chatbot

Here are ten answers our trial chatbot gave customers last week. Check each against the KFL facts sheet. I need to know which ones were wrong and what kind of wrong, so we can decide whether to keep the chatbot.

## Concept

**Always check against a trusted source**: the official document, the system of record, or a person who knows. The AI is not a source.

**Kinds of error**

| Error | What it looks like |
|---|---|
| Made-up fact | a confident statement that the source contradicts (an office that does not exist) |
| Wrong reasoning | facts are right but the conclusion is wrong (14 days, but counted from the wrong date) |
| Not in the sources | the source says nothing; the AI filled the gap (a name, a number) |

**Good habits**: read the source first; mark each answer accurate or not; write the line from the source as evidence; if the source is silent, say "not in sources" and do not guess either.

**Visual:** the interactive "Check it against the source" puts an AI answer beside the facts sheet and highlights matching and contradicting lines.

## Watch it done

Answer A5: "You have 14 days from the date you sent the parcel." The facts sheet says "within 14 days of the expected delivery date". The number is right, the starting point is wrong: wrong reasoning, and a customer could lose a claim because of it. Answer A10 names a chief executive. The facts sheet does not mention one: not in sources. The chatbot should have said it does not know.

## Lab

1. Open `AI/W01/ai-answers.csv` and `AI/W01/kfl-facts.md`.
2. Write `AI/W01/answers-checked.csv` with columns `id,accurate,error_type,evidence` (accurate: yes/no; error_type: `none`, `made_up_fact`, `wrong_reasoning` or `not_in_sources`; evidence: the facts-sheet line or "not in sources").
3. Run `lil-check ai-w01-m3`.

## Your variation

Write the two-sentence advice you would give Fatmata about keeping or stopping the chatbot, based on your results.

## Check

Answer the questions in this Mission's check.

## Workplace note

Checking AI output against the real source is the most valuable AI skill an employer can ask for. It is what turns AI from a risk into a help.
