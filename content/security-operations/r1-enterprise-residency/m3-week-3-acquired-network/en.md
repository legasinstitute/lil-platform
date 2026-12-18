---
id: m3-week-3-acquired-network
lang: en
title: "Week 3: the acquired network"
minutes: 1800
outcomes:
  - "Bring a newly acquired network under monitoring and respond to an intrusion in it."
  - "Recognise brute force, defence evasion and remote access tools."
  - "Ship a tested detection for Defender being disabled."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 3 rota

Harbour Couriers joined our monitoring on Monday. Expect noise while we learn the network, and expect it to be targeted: it has an exposed RDP server.

## This week's focus

Acquisitions: unknown assets, weak controls, exposed services. Brute force to success, Defender disabled, AnyDesk installed: a common ransomware precursor chain. Compare with KFL's approved build-server tuning (CHG-2101).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Deliverables

1. `SOC/RES/w3/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w3/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step).
3. `SOC/RES/w3/incident.md`: the week's incident: what happened, scope, impact, actions, recommendations.
4. `SOC/RES/w3/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl` (`lil-check sigma-test`).
5. Run `lil-check soc-res-w3` before the Friday review.

## Check

Answer the questions in this Mission's check.

## Workplace note

Residency weeks are assessed like a real job: reliability, judgement, clear handovers and how you respond to feedback, not only correct answers.
