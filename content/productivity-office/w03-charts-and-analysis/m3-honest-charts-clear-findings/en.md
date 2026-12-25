---
id: m3-honest-charts-clear-findings
lang: en
title: "Honest charts and clear findings"
minutes: 150
outcomes:
  - "Recognise charts that mislead."
  - "Write findings that state numbers and meaning."
  - "Separate facts from recommendations."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Can we trust these charts?

A supplier sent us charts to win a contract, and one of our own charts made a small rise look huge. Review the eight charts described in `charts-to-critique.csv`, then write me three findings about January I can read out at the meeting.

## Concept

**Ways charts mislead (on purpose or by accident):**
- `truncated_axis`: a column chart whose axis does not start at zero exaggerates differences.
- `too_many_slices`: pies with many slices cannot be compared.
- `3d_distortion`: 3D makes nearer parts look bigger.
- `no_labels`: no title, units or axis titles; the reader must guess.
- `wrong_chart_type`: a line joining categories that are not in time order suggests a trend that does not exist.
- `dual_axis`: two scales on one chart can be stretched to tell any story.
- `cherry_picked`: showing only the period that supports the message.
- `fine`: nothing wrong.

**Findings** are short statements a manager can act on. Each has a **number**, a **comparison** and **what it means**:

- Weak: "Fees were good."
- Strong: "Freetown-Makeni earned Le 57,776 in January, 22% of all fees, the most of any route."

Keep **facts** (what the data shows) separate from **recommendations** (what we should do). Say where the numbers come from.

These tricks are old and well catalogued — Darrell Huff wrote *How to Lie with Statistics* in 1954 and Edward Tufte calls the core rule *graphical integrity*: the size of the effect shown in the picture must match the size of the effect in the numbers. A truncated axis breaks that rule. At work, a misleading chart is not just bad manners; it leads managers to decisions the data does not support, and your name is on it.

**Visual:** the before-after "Truncated axis" shows the same data with an axis from Le 190,000 and from zero.

## Watch it done

Mohamed labels C1 as truncated_axis: "starts at Le 190,000". He writes his first finding from the pivot: "January fees totalled Le 257,571 from 240 deliveries." Second: the top route and its share. Third: "44 deliveries (18%) were late." Then a separate line: "Recommendation: review late deliveries on the two longest routes."

## Lab

1. Read `OFFICE/W03/charts-to-critique.csv`. Write `OFFICE/W03/chart-critique.csv` with columns `id,problem` using the names above.
2. Write `OFFICE/W03/findings.md` with at least three findings as a list: include January's total fees and the route with the highest fees, with numbers from your analysis.
3. Add one clearly marked recommendation.
4. Run `lil-check of-w03-m3`.

## Your variation

Find a chart in a newspaper or online. Is it honest? Which rule does it follow or break?

## Check

Answer the questions in this Mission's check.

## Workplace note

Managers remember the sentence, not the spreadsheet. Clear, numbered findings with honest charts are how analysts earn trust.
