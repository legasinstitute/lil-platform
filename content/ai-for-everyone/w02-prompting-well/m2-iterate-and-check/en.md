---
id: m2-iterate-and-check
lang: en
title: "Iterate and check"
minutes: 150
outcomes:
  - "Improve an AI draft step by step with follow-up prompts."
  - "List every factual claim in a draft and check each against a source."
  - "Correct the draft before it is used."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** The customer notice is going out tomorrow

Marketing used AI to draft a notice about our improved delivery times. It reads well. Before it goes to 12,000 customers, check every claim in it and fix what is wrong.

## Concept

**Iterate**: the first answer is a draft. Ask follow-ups: "shorter", "simpler words", "add the helpline hours", "use this exact wording for the claims rule". Each turn should make one clear improvement.

**Claim checking**: list every statement of fact (numbers, dates, times, rules, names, promises). For each, find the source and mark it **correct**, **incorrect** or **unverifiable**. Fix the incorrect ones; remove or confirm the unverifiable ones. A wrong promise in a customer notice can become a legal or reputational problem.

| Claim | Source | Verdict | Fix |
|---|---|---|---|
| Freetown parcels within 12 hours | facts sheet: within 24 hours | incorrect | "within 24 hours" |

**Visual:** the step-through "Draft, check, fix" takes the notice through three turns: claims highlighted, checked, corrected.

## Watch it done

Fatmata underlines six claims. "Up-country within 72 hours": facts sheet agrees. "Helpline open 24 hours a day": facts sheet says 08:00 to 18:00, Monday to Saturday. Incorrect. "Cash to your driver": the facts sheet says mobile money or bank transfer only. Incorrect, and dangerous: it invites fraud. She fixes the three and keeps the rest.

## Lab

1. Open `AI/W02/notice-draft.md` and `AI/W02/kfl-facts.md`.
2. Write `AI/W02/claim-check.csv` with columns `claim,source,verdict,fix`, one row per claim, numbered 1 to 6 in the order they appear.
3. Write the corrected notice in `AI/W02/notice-final.md`. You may use AI follow-up prompts to rewrite it; check the result again.
4. Run `lil-check ai-w02-m2`.

## Your variation

Ask an AI assistant to "check this notice for errors" without giving it the facts sheet. Does it find the three errors? Why or why not?

## Check

Answer the questions in this Mission's check.

## Workplace note

Claim checking is what editors, compliance officers and analysts do every day. Doing it on AI drafts is now part of most office jobs.
