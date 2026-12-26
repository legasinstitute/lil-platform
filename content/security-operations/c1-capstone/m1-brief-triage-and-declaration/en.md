---
id: m1-brief-triage-and-declaration
lang: en
title: "Capstone brief, triage and declaration"
minutes: 240
outcomes:
  - "Work an unseen incident end to end with no step-by-step guidance."
  - "Triage a mixed queue and recognise one incident across several alerts."
  - "Declare the incident with severity, roles and first actions."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Capstone: Nairobi, early hours of 3 November

Five alerts fired overnight in Nairobi and AWS, among the usual noise. From now on you are the lead analyst. I will not tell you what happened; the evidence will. Over two weeks you will triage, declare, investigate, scope, detect, hunt, report to management, and defend your work live in front of a panel.

## How the capstone works

| Mission | Output | Weight |
|---|---|---|
| M1 | triage and incident declaration | 10% |
| M2 | timeline and scope | 20% |
| M3 | detection rules and hunt | 20% |
| M4 | final report and management briefing | 30% |
| M5 | 20-minute live defence | 20% |

Rules: Work alone. You may use course notes, documentation and your own earlier work. AI tools may draft text only under your S6 policy; you must disclose any use and you are accountable for every claim.

**The environment**: the customer portal (nbo-portal01, PHP), the marketing site (nbo-web02), a static server (nbo-web03), the customer database (nbo-db01, PostgreSQL), the admin jump host (nbo-jump01), and AWS (bucket `kfl-nbo-backups`, IAM user `portal-backup`). Evidence and context are in `SOC/CAP/evidence/` (read README.txt first: the web log is in Nairobi local time).

**What good looks like**: every claim backed by a log line; decoys recognised; times in UTC; impact measured; clear writing for two audiences.

**Interactive:** Your first ten minutes as lead. Nairobi, 3 November, 06:10. Five alarms among the noise, and nobody tells you what happened.

## Lab

1. Run `lil-check seed soc-cap`. Read `SOC/CAP/evidence/README.txt`, `assets.csv` and `changes.csv`.
2. Triage `SOC/CAP/queue/alerts.jsonl` into `SOC/CAP/m1/triage.csv` (`alert_id,verdict,priority,action,reason`).
3. Write `SOC/CAP/m1/incident-declaration.md` (Summary, Severity, Impact, Initial scope, Roles, Next actions).
4. Run `lil-check soc-cap-m1`.

## Check

Answer the questions in this Mission's check.

## Workplace note

The capstone is built like a real shift: incomplete information, noise, a clock, and people who need answers. Treat it as your first incident as a lead.
