---
id: m2-week-2-insider-data-theft
lang: en
title: "Week 2: insider data theft"
minutes: 1800
outcomes:
  - "Handle a sensitive insider case discreetly with HR."
  - "Combine proxy, USB and file-share evidence."
  - "Ship a tested detection for uploads to unsanctioned storage."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 2 rota

A Lagos operations employee has resigned. The alerts about him this week need careful, discreet handling. Everything else is business as usual.

## This week's focus

Insider risk: leavers, unusual access, uploads to personal cloud storage, removable media. Facts only, no speculation about motives; route through the shift lead to HR.

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Deliverables

1. `SOC/RES/w2/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w2/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step).
3. `SOC/RES/w2/incident.md`: the week's incident: what happened, scope, impact, actions, recommendations.
4. `SOC/RES/w2/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl` (`lil-check sigma-test`).
5. Run `lil-check soc-res-w2` before the Friday review.

## Check

Answer the questions in this Mission's check.

## Workplace note

Residency weeks are assessed like a real job: reliability, judgement, clear handovers and how you respond to feedback, not only correct answers.
