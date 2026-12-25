---
id: m2-bias-and-fairness
lang: en
title: "Bias and fairness"
minutes: 150
outcomes:
  - "Measure whether an AI tool treats groups differently."
  - "Use the four-fifths rule of thumb as a warning sign."
  - "Recommend human review when results look unfair."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** The shortlisting tool

HR tried an AI tool to shortlist 200 driver applicants. Someone said it seems to favour Freetown applicants. Check the numbers and tell me whether we have a problem.

## Concept

AI learns from past data. If the past was unfair, or the data under-represents some people, the AI can **repeat or strengthen that unfairness**. This is **bias**.

**Check outcomes by group**: for each group, the **selection rate** is the number selected divided by the number who applied. Compare the rates.

**The four-fifths rule of thumb**: if one group's selection rate is less than 80% (four-fifths) of the highest group's rate, that is a warning sign of possible adverse impact. It comes from the US EEOC's long-standing Uniform Guidelines, and in 2023 the EEOC confirmed it applies to AI hiring tools too. It is not proof of discrimination, and passing it is not proof of fairness. It tells you to look closer and to involve people. The risk is real: in 2023 a tutoring company paid US$365,000 to settle the EEOC's first AI-hiring case, over software set to reject older applicants automatically.

**What to do**: pause automatic decisions, have people review, check which data the tool uses (location may stand in for other things, such as ethnicity or income), and ask the supplier how the tool was tested.

**Visual:** the chart "Selection rate by group" shows the two rates as bars with the 80% line drawn from the higher one.

## Watch it done

Fatmata uses COUNTIFS in the sheet: Freetown 51 of 120 shortlisted (42.5%); Provinces 16 of 80 (20.0%). Ratio 20.0 / 42.5 = 0.47, far below 0.8. She writes: "Warning sign of adverse impact against provincial applicants. Pause the tool; every decision reviewed by a person; ask the supplier what data it uses."

## Lab

1. Open `AI/W04/ai-shortlist.csv` (200 applicants).
2. Compute the selection rate for each region and the ratio of the lower rate to the higher.
3. Write `AI/W04/fairness-check.md`: the two rates as percentages (one decimal), the ratio, what the four-fifths rule of thumb says, and your recommendation.
4. Run `lil-check ai-w04-m2`.

## Your variation

The tool's supplier says "we never use region". How could the tool still treat regions differently? Give two possible reasons.

## Check

Answer the questions in this Mission's check.

## Workplace note

AI used in hiring, lending and services is increasingly regulated and audited. People who can check fairness with simple numbers are valuable in HR, operations and compliance.
