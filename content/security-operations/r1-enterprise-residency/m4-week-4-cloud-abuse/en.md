---
id: m4-week-4-cloud-abuse
lang: en
title: "Week 4: cloud abuse"
minutes: 1800
outcomes:
  - "Investigate cloud alerts with CloudTrail context."
  - "Separate approved public exposure from abuse."
  - "Ship a tested detection for activity in unused regions."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 4 rota

Final week. The cloud queue is busy: marketing's new website is going live and the developer programme is active.

## This week's focus

Cloud: leaked access keys, resource hijacking (crypto-mining), unused regions, security groups opened to the internet; approved public assets (CHG-2160).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Deliverables

1. `SOC/RES/w4/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w4/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step).
3. `SOC/RES/w4/incident.md`: the week's incident: what happened, scope, impact, actions, recommendations.
4. `SOC/RES/w4/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl` (`lil-check sigma-test`).
5. Run `lil-check soc-res-w4` before the Friday review.

## Check

Answer the questions in this Mission's check.

## Workplace note

Residency weeks are assessed like a real job: reliability, judgement, clear handovers and how you respond to feedback, not only correct answers.
