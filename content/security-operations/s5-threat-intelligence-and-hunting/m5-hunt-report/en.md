---
id: m5-hunt-report
lang: en
title: "The hunt report (Module S5 proof)"
minutes: 240
outcomes:
  - "Write a hunt report that others can repeat and act on."
  - "Turn hunt findings into a tested detection rule."
  - "Record intelligence and data gaps and feed them back."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S5 proof: GRAIN TIDE hunt report

Write up the hunt so that another analyst could repeat it next quarter, the incident team can act on it today, and GRAIN TIDE's behaviour is detected automatically from now on. This is your Module S5 proof.

## Concept

**Hunt report structure**

1. **Hypothesis**: as written before the hunt, with the intelligence behind it.
2. **Data sources**: what was searched, the time range, and known blind spots.
3. **Method**: the queries and analysis steps, in a form someone else can rerun.
4. **Findings**: hosts, accounts, indicators, with evidence; what was **not** found.
5. **Detections**: rules created from the hunt (Sigma, tested as in S3) so the hunt never has to be repeated by hand.
6. **Intelligence gaps**: what you still do not know (initial access route for NBO-OPS-02? data stolen?).
7. **Recommendations**: incident response for affected hosts, controls, data collection.

**Closing the loop**: the hunt's results go back into the intelligence cycle (new indicators, a sighting back to the ISAC with approval and TLP), into detection engineering (rules), and into incident response (new incidents).

**Visual:** the step-through "Hunt loop" shows intelligence → hypothesis → hunt → findings → detections, incidents and shared intelligence → new direction.

## Watch it done

Wanjiru turns the hunt into a Sigma rule: `schtasks.exe` with `/create` and an action that runs `rundll32` on a DLL under `\AppData\Roaming\`. She tests it over 30 days of fleet data: both malicious task creations match; the OneDrive tasks (an .exe under AppData\Local) do not. She files the rule through the S3 detections repository and opens incidents for both hosts.

## Lab: Module S5 proof

1. Write `SOC/S5/proof/hunt-report.md` with sections Hypothesis, Data sources, Method, Findings, Detections, Intelligence gaps, Recommendations (700 words or more), naming both affected hosts and the new domain.
2. Put at least one Sigma rule in `SOC/S5/proof/rules/` that catches both malicious task creations with five or fewer false positives over the 30 days of fleet data.
3. Run `lil-check soc-s5-proof`, then submit for tutor review against the S5 rubric.

## Your variation

Write the three-sentence message to the ISAC sharing what KFL found. What TLP do you choose, and what do you leave out?

## Check

Answer the questions in this Mission's check.

## Workplace note

A hunt report with reproducible queries and a tested rule is strong evidence of senior-analyst thinking. Many hiring managers ask candidates to walk through exactly this kind of work.
