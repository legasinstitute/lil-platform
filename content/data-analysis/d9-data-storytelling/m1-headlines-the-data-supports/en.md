---
id: m1-headlines-the-data-supports
lang: en
title: "Headlines the data supports"
minutes: 150
outcomes:
  - "Check that a headline matches the data."
  - "Spot unsupported and misleading claims."
  - "Write precise headlines."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Check the draft headlines

The communications team drafted headlines for the half-year update (`headlines.csv`). Mark each as supported, unsupported or misleading.

## Concept

A data headline must be **true**, **precise** and **fair**:
- **supported**: the data shows it, at the stated level of precision.
- **unsupported**: the data contradicts it or does not show it (wrong office, wrong number, "doubled" when it rose 40%).
- **misleading**: the numbers might be technically right, but the framing deceives: a causal claim from correlation, a truncated axis, cherry-picked periods.

Check every number against your own analysis (D2 to D8). Prefer specific statements: "Accra had the highest on-time rate (60.5%)" beats "Accra is the best office".

**Interactive:** Supported, unsupported, misleading. Six headlines for the same half-year. Three of them would embarrass you.

## Watch it done

Achieng checks H6, "Revenue doubled from January to June": monthly revenue rose from about $6,200 to $8,800, around 40%: unsupported.

## Lab

1. Run `lil-check seed da-d9`. Read `DATA/D9/headlines.csv` and check each against the data.
2. Write `DATA/D9/headline-review.csv` (`id,verdict`): `supported`, `unsupported`, `misleading`.
3. Run `lil-check da-d9-m1`.

## Your variation

Rewrite every unsupported or misleading headline so it is true and fair.

## Check

Answer the questions in this Mission's check.

## Workplace note

Analysts protect their organisation's credibility by checking every public number.
