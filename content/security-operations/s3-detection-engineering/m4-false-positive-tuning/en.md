---
id: m4-false-positive-tuning
lang: en
title: "False-positive tuning"
minutes: 150
outcomes:
  - "Analyse alert noise and find its root causes."
  - "Tune rules with narrow, documented filters that do not open blind spots."
  - "Decide between tuning, accepting, or replacing a noisy rule."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** 400 alerts a day, 2 real

Our "suspicious PowerShell" rule produced 400 alerts yesterday. Analysts now ignore it, which is worse than having no rule. Tune it, without creating the blind spot an attacker would love.

## Concept

**Alert fatigue** is a security risk: when most alerts are false, real ones get missed.

**Tuning process**

1. **Group** the false positives by what drives them: user, host, parent process, command-line pattern, time.
2. **Understand** each group: is it legitimate business activity? Who owns it?
3. **Choose the narrowest filter** that removes it: a specific signed script path + signer + parent, not "any PowerShell by IT".
4. **Check the blind spot**: could an attacker easily imitate the filtered pattern (same folder writable by users? same account?) If yes, tune differently.
5. **Document** every filter in the rule (comment or `falsepositives`), with owner and review date.
6. **Retest** with positives and near misses (Mission 3).

**Good vs bad filters**

| Bad (wide) | Better (narrow) |
|---|---|
| `User: 'svc-*'` | `User: 'svc-deploy'` AND `ParentImage: 'C:\Program Files\KFL\deploy\agent.exe'` |
| `CommandLine\|contains: 'Program Files'` | `Image` exact path AND signer = KFL code-signing certificate |
| exclude a whole host | exclude a specific scheduled task on that host |

**Other options**: lower the `level` and route to a dashboard instead of the alert queue; **aggregate** (alert once per host per day); add **context enrichment** (asset criticality, user role); or **replace** the rule with a more specific behaviour.

**Measure before and after**: alerts per day, precision, and recall on positives.

**Visual:** the step-through "From 400 to 3" shows the noise grouped by parent process, three narrow filters applied one by one, and the recall check at each step.

## Watch it done

Wanjiru groups the 400 alerts: 310 from the IT deployment agent (signed, fixed path, runs as `svc-deploy`), 60 from a monitoring script on servers (fixed path, read-only folder), 25 from analysts running PowerShell on the SOC jump host, 5 others. She filters the first two narrowly (path + signer + parent), routes the jump host to a low-severity dashboard instead of excluding it, and keeps the 5. After: 7 alerts per day, both real incidents in the test set still caught.

## Lab

1. Run the kit's deliberately noisy rule `SOC/S3/noisy/suspicious_powershell.yml` over `benign-2w.jsonl` and the attack set. Record alerts per day and recall.
2. Group the false positives; write a table of groups with counts, cause and owner.
3. Tune the rule with narrow filters (document each), and route at least one group without excluding it.
4. Re-measure: alerts per day under 10, recall unchanged on the attack set.
5. Write `SOC/S3/m4/tuning-note.md`: before/after, each filter with its blind-spot assessment.
6. Run `lil-check soc-s3-m4`.

## Your variation

A manager asks you to exclude the CEO's laptop from all rules "because he complains about alerts". Write your reply.

## Check

Answer the questions in this Mission's check.

## Workplace note

Tuning is most of a detection engineer's day. Mature SOCs track noise per rule, review filters on a schedule, and require justification for every exclusion. Attackers know that wide exclusions exist and deliberately use excluded paths and accounts.
