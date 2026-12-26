---
id: m2-reviewing-a-questionnaire
lang: en
title: "Reviewing a security questionnaire"
minutes: 150
outcomes:
  - "Read supplier answers critically."
  - "Spot missing, outdated and weak evidence."
  - "Ask follow-up questions."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** The cloud host's answers

Our tracker's cloud host returned its security questionnaire (`questionnaire.csv`). Review six answers.

## Concept

Supplier answers are claims; check them like an auditor (G6).
- `missing_evidence`: "Yes" without proof, or "available on request".
- `outdated_evidence`: reports older than about 12 months or covering an old period (for example a SOC 2 Type II report whose period ended long ago).
- `weak_commitment`: a commitment that does not meet your needs or the law (breach notice to customers in 30 days when you must notify a regulator within 72 hours).
- `ok`: clear answer with suitable, current evidence.

**Independent assurance**: SOC 2 Type II (controls tested over a period), ISO/IEC 27001 certificate (check scope and validity), penetration test summaries. Read the scope and exceptions, not just the cover page.

**Interactive:** An answer in the questionnaire. The supplier wrote 'yes' forty times. Read four of the answers like an auditor.

## Watch it done

Ngozi flags Q3: breach notice to customers within 30 days: KFL must notify regulators within 72 hours, so the supplier must tell KFL much faster, for example within 24 hours: weak_commitment.

## Lab

1. Read `GRC/G8/questionnaire.csv`.
2. Write `GRC/G8/questionnaire-review.csv` (`id,finding`) with `ok`, `missing_evidence`, `outdated_evidence`, `weak_commitment`.
3. Run `lil-check grc-g8-m2`.

## Your variation

Write the follow-up email to the supplier asking for the missing items.

## Check

Answer the questions in this Mission's check.

## Workplace note

Questionnaire review is the most common TPRM task; doing it sharply saves organisations from bad contracts.
