---
id: m4-review-of-ai-triage-notes
lang: en
title: "Written review of AI triage notes (Module S6 proof)"
minutes: 210
outcomes:
  - "Write an evidence-based review of an AI tool's triage output."
  - "Quantify accuracy and dangerous errors."
  - "Recommend whether and how the tool should be used."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S6 proof: should we roll it out?

The SOC manager has to decide whether the assistant goes to all analysts. Give her a written review of the twelve pilot notes: accuracy, error types, the dangerous errors in detail, and a recommendation with conditions. This is your Module S6 proof.

## Concept

**Review structure**

1. **Summary**: accuracy (for example "5 of 12 notes accurate"), number of dangerous errors, recommendation in one sentence.
2. **Method**: how each note was checked (evidence first, claims, context, ATT&CK lookup, independent verdict).
3. **Findings**: a table of all twelve notes and error types; patterns (what kinds of mistakes, and when).
4. **Dangerous errors**: each one with the evidence, what the AI said, what would have happened, and why it happened (missing context, injection, reasoning).
5. **Recommendations**: conditions for use (human approval, context sources, injection filtering, redaction), measurement (weekly sampling, error targets), and what it must never do.
6. **Conclusion**.

**Writing with numbers**: say what the sample is (twelve notes is small), give counts, and do not claim more than the sample shows.

**Interactive:** Pilot results. Twelve notes, five accurate, four dangerous. What do you recommend, and how sure can you be?

## Watch it done

Wanjiru's summary: "Five of twelve notes were accurate. Four errors would have closed real attacks, including one caused by an attacker's instruction in a user agent. Recommendation: allow the assistant for drafting only, with human approval of every verdict, context files supplied in each prompt, and log fields marked as untrusted; re-measure after 200 reviewed notes."

## Lab: Module S6 proof

1. Write `SOC/S6/proof/review.csv` (same format as Mission 2, final version).
2. Write `SOC/S6/proof/review.md` with sections Summary, Method, Findings, Dangerous errors, Recommendations, Conclusion (600 words or more), discussing every dangerous error by note ID.
3. Run `lil-check soc-s6-proof`, then submit for tutor review against the S6 rubric.

## Your variation

Write the one-paragraph version for the CFO, who asked "Can AI replace some of our analysts?".

## Check

Answer the questions in this Mission's check.

## Workplace note

Evaluating tools with evidence, and writing a recommendation a manager can act on, is a senior skill. A clear review of an AI tool is a timely portfolio piece.
