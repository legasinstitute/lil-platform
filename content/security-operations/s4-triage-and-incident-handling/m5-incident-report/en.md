---
id: m5-incident-report
lang: en
title: "The incident report (Module S4 proof)"
minutes: 240
outcomes:
  - "Write an incident report for both executives and technical readers."
  - "State root cause, impact and data volume from evidence."
  - "Give prioritised recommendations and lessons learned."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S4 proof: the Freetown report

The incident is contained. The CFO, the insurer and the post-incident review need the report by Friday. It must be readable in two minutes by an executive and defensible line by line by a technician. This is your Module S4 proof.

## Concept

**Structure**

1. **Executive summary** (half a page): what happened, impact, whether it is over, the three most important recommendations. No jargon.
2. **Timeline**: the key events in UTC (from Mission 4), with the full CSV attached.
3. **Scope**: affected hosts, accounts, data and external infrastructure, and what was checked and found **not** affected.
4. **Root cause**: the chain of weaknesses that allowed it (for example MFA push without number matching, a privileged service account usable from any machine, no alert on rclone), not a person to blame.
5. **Impact**: data affected (what, how much, whose), systems and downtime, legal and regulatory implications. Data volume is measured, not guessed: sum the bytes sent to the attacker.
6. **Actions taken**: containment, eradication and recovery, with times.
7. **Recommendations**: prioritised, each with owner, effort and the risk it reduces; quick wins first.
8. **Lessons learned**: what worked, what did not (detection, response, communication), and what changes.

**Writing well**: facts with sources; confirmed vs. assessed vs. unknown kept separate; consistent UTC times; no blame; numbers with units.

**Blameless review**: people acted on the information and tools they had. The question is which controls and processes failed, so that they can be fixed.

**Visual:** the annotated example "A good report page" marks where an executive's eyes go, where evidence is cited, and how confirmed and assessed statements are worded differently.

## Watch it done

Wanjiru's root cause: "The attacker obtained m.kamara's password (route not yet confirmed) and generated 23 MFA push requests until one was approved. Push approval without number matching allowed this. From FNA-FIN-02 the attacker dumped credentials, including svc-backup, which is allowed to log on from any machine. No detection existed for rclone or large uploads to new destinations." Impact: "4.4 GB sent to 203.0.113.140 between 03:02 and 03:49 UTC (sum of bytes in Zeek, confirmed by the firewall)."

## Lab: Module S4 proof

1. Write `SOC/S4/proof/incident-report.md` with sections Executive summary, Timeline, Scope, Root cause, Impact, Actions taken, Recommendations, Lessons learned (900 words or more).
2. Measure the data volume from the evidence and state it in GB.
3. Name the ATT&CK techniques used.
4. Keep `SOC/S4/m4/timeline.csv` passing its check.
5. Run `lil-check soc-s4-proof`, then submit for tutor review against the S4 rubric.

## Your variation

Write the executive summary a second time in 100 words for a board slide.

## Check

Answer the questions in this Mission's check.

## Workplace note

An incident report is the work product that leaves the SOC and reaches executives, insurers and regulators. A clear one, with measured impact and practical recommendations, is a portfolio piece that shows you can be trusted with a real incident.
