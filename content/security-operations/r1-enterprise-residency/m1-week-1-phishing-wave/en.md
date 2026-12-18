---
id: m1-week-1-phishing-wave
lang: en
title: "Week 1: phishing wave"
minutes: 1800
outcomes:
  - "Run five SOC shifts with triage, handovers and check-ins."
  - "Investigate a business email compromise from phishing click to mailbox rule."
  - "Ship a tested detection for malicious inbox rules."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 1 rota

A wave of fake invoices hit Finance and Operations on Monday. Most of your week is the normal queue; one thread in it is a real compromise.

## This week's focus

Business email compromise: lookalike domains, credential phishing, suspicious sign-ins, inbox rules that hide or forward mail. Separate the real attack from the phishing simulation (SIM-12) and approved forwarding (CHG-2001).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Deliverables

1. `SOC/RES/w1/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w1/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step).
3. `SOC/RES/w1/incident.md`: the week's incident: what happened, scope, impact, actions, recommendations.
4. `SOC/RES/w1/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl` (`lil-check sigma-test`).
5. Run `lil-check soc-res-w1` before the Friday review.

## Check

Answer the questions in this Mission's check.

## Workplace note

Residency weeks are assessed like a real job: reliability, judgement, clear handovers and how you respond to feedback, not only correct answers.
