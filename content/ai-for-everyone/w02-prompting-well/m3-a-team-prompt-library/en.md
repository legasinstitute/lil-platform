---
id: m3-a-team-prompt-library
lang: en
title: "A team prompt library"
minutes: 120
outcomes:
  - "Turn good prompts into reusable templates for a team."
  - "Build privacy steps and checking steps into every template."
  - "Write prompts other people can use safely."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** One shared set of prompts

People keep reinventing prompts, and some paste customer details into public tools. Build a shared library of at least eight prompts the Freetown office can reuse: what each is for, the prompt itself, what to remove before pasting, and how to check the answer.

## Concept

A **prompt template** has placeholders in square brackets: `[CUSTOMER COMPLAINT WITH NAMES REMOVED]`, `[DATE]`. Each library entry has four parts:

- **Purpose**: the job it does (reply to a late-delivery complaint).
- **Prompt**: the full template with role, task, context placeholders, format and constraints.
- **Remove before pasting**: what must be taken out first (names, phone numbers, account numbers, anything confidential).
- **How to check**: what to verify in the answer (dates, fees, promises against the facts sheet).

Keep the library where the team can find it, and review it when rules change.

**Interactive:** A library card. One good prompt helps you once. On a card with four parts it helps the whole team.

## Watch it done

Fatmata's first entry: Purpose: reply to a late-delivery complaint. Prompt: "You are a KFL customer care assistant... Complaint: [COMPLAINT, NAMES AND NUMBERS REMOVED]. Facts: [RELEVANT LINES FROM THE FACTS SHEET]. Draft a reply under 120 words. Do not promise refunds." Remove before pasting: customer name, phone, address, parcel value. How to check: delivery times and claim rules against the facts sheet; no refund promise.

## Lab

1. Write `AI/W02/prompt-library.md` with at least eight `## Prompt N` entries for real office jobs at KFL (complaints, meeting summaries, job adverts, schedules, translations, training material...).
2. Every entry must contain `Purpose:`, `Prompt:`, `Remove before pasting:` and `How to check:`.
3. Run `lil-check ai-w02-m3`.

## Your variation

Ask a colleague, friend or family member to use one of your prompts without help. What did they misunderstand? Improve the entry.

## Check

Answer the questions in this Mission's check.

## Workplace note

A good team prompt library saves hours and prevents data leaks. It is a practical deliverable you can show an employer.
