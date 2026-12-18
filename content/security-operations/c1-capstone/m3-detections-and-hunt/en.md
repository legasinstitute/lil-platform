---
id: m3-detections-and-hunt
lang: en
title: "Detections and hunt"
minutes: 360
outcomes:
  - "Write tested Sigma rules for several stages of the attack across log sources."
  - "Keep false positives low against the real evidence."
  - "Hunt for persistence the alerts did not show."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Never again by surprise

Only five alerts fired, and nothing fired for the cloud backup download or the persistence. Write detections that would have caught this attack earlier, test them against the evidence, and hunt for anything the alerts missed.

## Guidance

- Cover at least four different attacker behaviours across at least two log sources (process, authentication, DNS, CloudTrail).
- Test against the evidence: the normal nightly `pg_dump` by postgres, admin `sudo`, mail server TXT queries and the approved key rotation must not fire.
- Hunt with a hypothesis (S5). The attacker had the deploy key and root on the portal: where else could they have gone?

Rules: Work alone. You may use course notes, documentation and your own earlier work. AI tools may draft text only under your S6 policy; you must disclose any use and you are accountable for every claim.

## Lab

1. Put three or more Sigma rules in `SOC/CAP/rules/` (with tests and runbooks as in S3 if you have time; they count in the report).
2. Write `SOC/CAP/m3/hunt.md`: hypothesis, queries, findings.
3. Run `lil-check soc-cap-m3`.

## Check

Answer the questions in this Mission's check.

## Workplace note

Turning an incident into detections is what makes a SOC better after every incident. Panels always ask: what would have caught this sooner?
