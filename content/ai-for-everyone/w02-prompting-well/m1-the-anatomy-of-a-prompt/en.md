---
id: m1-the-anatomy-of-a-prompt
lang: en
title: "The anatomy of a prompt"
minutes: 150
outcomes:
  - "Write prompts with a role, task, context, format and constraints."
  - "Give the AI the information it needs instead of hoping it knows."
  - "Use examples to show the style you want."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** "Write email" is not a prompt

The team's prompts are one or two words long and the answers are useless. Rewrite these six so anyone at KFL can copy the pattern.

## Concept

A **prompt** is the instruction and information you give an AI tool. The AI only knows what is in its training and what you tell it, so a good prompt carries the context.

**Five parts of a strong prompt**

1. **Role**: who the AI should act as ("You are a customer service assistant at a delivery company in Sierra Leone").
2. **Task**: exactly what to do ("Draft a reply to this complaint").
3. **Context**: the facts it needs (the complaint, KFL's rules, what you have already done). Remove personal data first (Week 4).
4. **Format**: what the output should look like (length, bullets or paragraphs, headings, tone).
5. **Constraints**: limits and rules ("under 120 words", "do not promise a refund", "plain English", "say if you are unsure").

**Examples help**: paste one good example and say "match this style".

**Ask it to show uncertainty**: "If the information is not in the text I gave you, say so." This reduces made-up answers but does not remove them: you still check.

**Interactive:** From two words to a working prompt. 'write email' gives you something useless. Add five parts, one at a time.

## Watch it done

"write email" becomes:
Role: You are an assistant in KFL's Freetown office.
Task: Draft an email to Kenema depot staff about the new 06:00 truck departure.
Context: From Monday 7 April the Kenema truck leaves Freetown at 06:00 instead of 08:00, so parcels must be at the depot by 17:00 the day before. Depot manager: Musa Koroma.
Format: Subject line, then 3 short paragraphs.
Constraints: Under 120 words, friendly, plain English, no new rules beyond these.

## Lab

1. Run `lil-check seed ai-w02` and open `AI/W02/weak-prompts.md`.
2. Rewrite all six in `AI/W02/prompts.md`, one `## Prompt N` section each, with lines starting `Role:`, `Task:`, `Context:`, `Format:` and `Constraints:`. Invent realistic KFL details where needed.
3. Try at least two of them in an AI assistant you are allowed to use, and note what changed compared with the weak version.
4. Run `lil-check ai-w02-m1`.

## Your variation

Take one prompt and add an example of the style you want. What changed in the answer?

## Check

Answer the questions in this Mission's check.

## Workplace note

Clear prompts are clear instructions. The same skill makes you better at briefing colleagues, suppliers and contractors.
