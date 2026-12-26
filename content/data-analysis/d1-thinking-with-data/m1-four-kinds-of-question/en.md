---
id: m1-four-kinds-of-question
lang: en
title: "Four kinds of question"
minutes: 120
outcomes:
  - "Recognise descriptive, diagnostic, predictive and prescriptive questions."
  - "Turn vague requests into answerable questions."
  - "Match questions to methods."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Everyone wants 'insights'

Managers send me requests like 'give me insights on deliveries'. Before we analyse anything we must know what kind of question we are answering. Classify the eight questions in `questions.csv`.

## Concept

Analytics questions come in four kinds, from easiest to hardest:
- **Descriptive**: what happened? Counts, totals, averages. "How many deliveries did Lagos make in March?"
- **Diagnostic**: why did it happen? Breakdowns, comparisons, root causes. "Why did ratings drop in May?"
- **Predictive**: what is likely to happen? Forecasts, models. "How many parcels next December?"
- **Prescriptive**: what should we do? Options compared against goals. "How many drivers should we hire to reach 95% on time?"

**Make questions answerable**: who needs it, which decision it supports, which metric, which period, which data. "Insights on deliveries" becomes "Which offices missed the 24-hour city promise most often from January to June, and why?"

Most business value comes from doing descriptive and diagnostic work well; predictive and prescriptive need more data and care.

**Interactive:** Four kinds of question. Mariama says 'parcels are late'. Climb four steps from what happened to what we should do.

## Watch it done

Achieng takes Q4, "Which route plan should Freetown use to cut late deliveries?": it asks what to do: prescriptive. Q1, a count for one month: descriptive.

## Lab

1. Run `lil-check seed da-d1` and read `DATA/D1/questions.csv`.
2. Write `DATA/D1/question-types.csv` (`id,type`): `descriptive`, `diagnostic`, `predictive`, `prescriptive`.
3. Run `lil-check da-d1-m1`.

## Your variation

Rewrite 'give me insights on deliveries' as three answerable questions of different kinds.

## Check

Answer the questions in this Mission's check.

## Workplace note

Analysts who clarify the question first save days of wasted work. Interviewers often test exactly this.
