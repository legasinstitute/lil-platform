---
id: m1-alert-triage
lang: en
title: "Alert triage"
minutes: 180
outcomes:
  - "Triage alerts quickly and consistently: verdict, priority, action, reason."
  - "Use context (assets, users, change calendar) to separate real attacks from noise and from authorised activity."
  - "Escalate every true positive without delay and record why."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** The overnight queue

Forty alerts came in overnight across all four offices. Most will be noise; a few will not. Work through the queue, decide each one, and escalate anything real before the morning shift starts. Write down your reason for every decision: the next analyst, and any auditor, must be able to follow it.

## Concept

**Triage** is a fast, structured decision for each alert, not a full investigation. For every alert answer four questions:

1. **Is it real?** Did the behaviour the rule describes actually happen? If not, it is a **false positive** (FP): the rule fired on something else.
2. **Is it malicious?** It happened, but was it authorised? A real, authorised event (a vulnerability scanner scanning, a joiner being added to a group under a change ticket) is a **benign true positive** (BTP).
3. **How urgent?** Priority from impact and confidence: P1 act now, P2 within the hour, P3 today, P4 close or tune.
4. **What next?** Close with reason, tune the rule, ask the owner, or **escalate** to an incident.

**Verdicts used at KFL**

| Verdict | Meaning | Typical action |
|---|---|---|
| true_positive | malicious or unauthorised activity happened | escalate, contain |
| benign_true_positive | activity happened and is authorised | close, consider a tuning filter |
| false_positive | activity did not happen as the rule assumes | close, tune the rule |

**Context sources**: the **asset list** (what the machine is, who owns it, how critical), the **user list** (role, privilege, normal behaviour), the **change calendar** (approved work and its window). An alert inside an approved change window, by the named owner, doing what the change says, is usually BTP. Outside the window, or doing more than the change describes, it is not.

**Rules of thumb**

- Never close a real attack to clear the queue. When in doubt, escalate with your doubt written down.
- Group related alerts: four alerts on Freetown hosts within two hours, sharing an account, are one story.
- Priority depends on the asset: a critical server or a domain controller raises it.
- A reason is evidence, not opinion: "10.10.5.5 is the authorised scanner (assets.csv)", not "looks fine".

**Visual:** the step-through "One alert, four questions" walks an alert through real?, malicious?, how urgent?, what next?, with the context file that answers each.

## Watch it done

Wanjiru opens A-4xxx "Password spray against domain" on FNA-DC01: 12 failures, all for i.sesay, from 10.20.1.66. A spray tries many accounts; this is one account. users.csv says i.sesay changed her password that day. Verdict false_positive, P4, close, reason: "single account, own laptop, after password change; rule threshold counts failures not accounts, tuning ticket raised". The next alert, "MFA push fatigue" for m.kamara from 185.220.101.44, 23 prompts then approved at 02:24: nothing in the change calendar, a foreign IP, a finance manager. Verdict true_positive, P1, escalate. She notices three more Freetown alerts after it and links them.

## Lab

1. Run `lil-check seed soc-s4`. Open `SOC/S4/queue/alerts.jsonl` and the context files in `SOC/S4/queue/context/`.
2. Triage all 40 alerts into `SOC/S4/m1/triage.csv` with columns `alert_id,verdict,priority,action,reason`. Verdict is one of `true_positive`, `benign_true_positive`, `false_positive`; priority P1 to P4.
3. Every true positive must be P1 or P2 with an action that escalates or contains.
4. Note which alerts belong together, and which rules need tuning, in `SOC/S4/m1/notes.md`.
5. Run `lil-check soc-s4-m1`.

## Your variation

Your shift has 40 alerts and 60 minutes. Plan your order of work before you start: which alerts do you open first and why? Write it at the top of `notes.md`, then check afterwards whether the plan would have found the P1s first.

## Check

Answer the questions in this Mission's check.

## Workplace note

Triage speed and consistency are what SOC managers measure first in a new analyst. Clear, evidence-based reasons are what make your closes trusted, and what protect you when a closed alert is reviewed later.
