---
id: m5-residency-record
lang: en
title: "Residency record (Enterprise Residency proof)"
minutes: 300
outcomes:
  - "Compile an accurate residency record with evidence."
  - "Reflect on feedback and growth."
  - "Prepare the record for supervisor sign-off and employers."
  - "State the setting and your results exactly, never overstated."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Your residency record

Four weeks done. Put together the record that your supervisor will sign and that you can show employers: what you did, how much, how well, with evidence. Accuracy is everything — never overstate the setting, your role or your results, because an employer will check.

## Before you begin

This is the closing proof of the whole Security Operations path. You compile four weeks of work into one honest, evidence-indexed record, ready for supervisor sign-off.

```console
$ head -3 SOC/RES/record/hours.csv
date,start_utc,end_utc,hours,activity
2027-11-03,06:00,09:00,3.0,"onboarding: read runbook and context, started log"
```

The one idea to hold: **the residency record is a truthful account of what you did, how much, and how well — and its single most important property is accuracy, because it will be read by people who can and will verify it.** It pulls together your hours (120+, matching the log you kept as you went), the alerts and shifts you worked, the four incidents you handled, the four detections you shipped, your supervisor's feedback *including the criticism*, and your honest reflection on how your work changed. The discipline that has run through the whole path — facts with evidence, no overstatement, confirmed versus assessed — applies now to describing your own work: you state it was the simulated KFL SOC residency (or a named host placement if you had one), you copy feedback faithfully, and you index every claim to a file. An accurate record is a credential; an inflated one is a liability the moment it is checked.

## Concept

The record turns four weeks of practice into something an employer can trust: it shows not just that you *can* investigate, but that you did so reliably over time, took feedback, and can describe your own work honestly — the qualities the residency was built to develop.

### The record's sections

`SOC/RES/record/residency-record.md`:

| Section | Contents |
|---|---|
| Overview | where and when — state it was the simulated KFL SOC residency, or name the host organisation if you had a confirmed host placement |
| Hours | total from `hours.csv` (120+), matching the log exactly |
| Work completed | alerts triaged, shifts worked, check-ins attended |
| Incidents | the four (one paragraph each): BEC, insider, acquisition, cloud |
| Detections | the four rules and what each catches |
| Supervisor feedback | copied from your Friday reviews — including criticism |
| Reflection | what changed in how you work over the four weeks |
| Evidence index | paths to every file (triage, shift logs, incidents, rules) |

### Accuracy is the record's core

```text
Overstated (do not write):        Accurate (write):
"Worked as a SOC analyst at KFL"   "Completed the LIL simulated KFL SOC
                                     residency (fictional enterprise)"
"Stopped a ransomware attack"       "Detected a ransomware-precursor chain
                                     on an acquired host in week 3; recommended
                                     containment (see w3/incident.md)"
"Supervisor praised my work"        [the supervisor's actual words, copied]
```

Numbers must be consistent: the hours in the record equal the sum in `hours.csv`; the incident count is four; the detection count is four. An employer who checks one inconsistency doubts the whole record.

### Reflection and feedback

Copy the supervisor feedback faithfully, criticism included — a record that shows only praise is not credible, and showing how you *responded* to criticism is more impressive than never having received any. The reflection is your own honest account of what changed: a handover habit you fixed, a kind of alert you now triage faster, a mistake you learned from.

## Watch it done

The method, not your record. Wanjiru shows a new graduate how to write theirs. First the Overview: "state exactly what it was — the simulated residency — because the first inflated word costs you the reader's trust in everything after it." She totals the hours from the log, not from memory, and checks the record's figure matches to the decimal. For each incident she writes one factual paragraph with a path to the evidence. She copies the supervisor's feedback verbatim — "good handovers; needs to escalate insider cases faster" — and does not soften the second half. The reflection is specific: "In week 1 my handovers were vague; after the week-1 review I started naming owners and next steps, and week 2's shift lead noted the difference." Every claim in the record points to a file. "This is a credential," she says, "so it has to survive being checked — and the honest version always does."

## Lab: residency proof

1. Complete `SOC/RES/record/hours.csv` (at least **120 hours** across the four weeks and onboarding).

```csv
date,start_utc,end_utc,hours,activity
2027-11-03,06:00,09:00,3.0,onboarding
2027-11-04,06:00,12:00,6.0,"w1 shift 1: triage + BEC investigation"
```

The record then summarises, truthfully, what the log and your deliverables show:

```text
Overview: LIL simulated KFL SOC residency (fictional enterprise), 4 weeks + onboarding.
Hours: 123.5 (from hours.csv).
Incidents: 4 (BEC, insider, acquired-network intrusion, cloud key abuse).
Detections: 4 tested Sigma rules.
Supervisor feedback: <copied verbatim, criticism included>.
```
2. Write `SOC/RES/record/residency-record.md` with all eight sections.
3. Run `lil-check soc-res-proof` (all four weeks must pass), then submit for supervisor sign-off.

**Try it yourself:** before writing the record, total your `hours.csv` and check it is at least 120 and that you can tie each block of hours to a shift log entry. If the total is short, or an entry has no corresponding work, fix the *log* (by doing or documenting the work), never the record — inflating the number to reach 120 is the one failure that invalidates everything, because it is the easiest thing for an employer to check.

## Common mistakes

- Overstating the setting. "A SOC analyst role at KFL" is false; "the simulated KFL SOC residency" is true — the first inflated claim destroys the record's credibility when verified.
- A total that does not match the log. The record's hours must equal `hours.csv` exactly; any mismatch reads as either sloppiness or inflation.
- Quoting only the positive feedback. A record with no criticism is not believable; copy the supervisor's words faithfully and show how you responded.
- A vague reflection. "I learned a lot" says nothing; name a specific habit you changed and the evidence that it changed.
- An unindexed claim. Every incident, detection and number should point to a file; a claim with no evidence path is one an employer cannot verify and therefore will not trust.

## Go deeper

The residency record is the capstone of a portfolio-driven course because it is the document that most directly answers an employer's real question: not "can you pass a test?" but "can we trust you to do this work reliably, honestly, and with good judgement?" Everything the record contains — the hours logged as you went, the four incidents with evidence, the detections you shipped, the feedback you took and acted on — is proof of exactly those qualities, which is why its accuracy is non-negotiable. A SOC runs on trust (in your verdicts, your escalations, your reports), and a record that is caught overstating even a small thing undermines the one asset the whole profession depends on.

Honesty in self-description is itself a professional skill, and the one this final mission exists to instil. The same discipline you applied to incident reports — state what is confirmed, mark what is assessed, never claim what you cannot show — applies to describing your own work, and it is harder, because the temptation to inflate is personal. The analysts who build lasting careers are the ones whose word can be relied on completely, including about themselves; a slightly more modest record that is exactly true is worth far more than an impressive one that cannot survive a reference check.

**Think it through:** your honest hours total comes to 116, just under the 120 the record requires. What do you do? *(You do not write 120. You address the shortfall honestly: if there is genuine residency work you did but did not log, document it accurately in hours.csv now (with real dates and activities) to bring the total up; if there is not, you complete the remaining work — another partial shift, finishing a detection's tests and runbook — and log it as you do it, then total again. The record's number must equal the real, evidenced log; inflating 116 to 120 is the single falsification that invalidates the entire record, and it is trivial for a supervisor or employer to catch against the shift logs. Short-but-true, then made true by real work, always beats padded.)*

## Check yourself

1. How should the record describe the setting?
2. What must the record's hours total match?
3. How is supervisor feedback recorded — and why include criticism?
4. What makes a reflection credible?
5. Your honest hours come to 116 against a 120 requirement. What do you do?

**Answers.**
1. Exactly what it was — the simulated KFL SOC residency (or a named confirmed host placement); never overstated as a real job.
2. The sum in `hours.csv` exactly — any mismatch reads as sloppiness or inflation.
3. Copied faithfully, including criticism; a record showing only praise is not believable, and showing how you responded to criticism is more impressive than having received none.
4. Specificity with evidence — a named habit you changed and proof it changed — rather than a vague "I learned a lot".
5. Bring the log up honestly by documenting genuine un-logged work, or complete and log real additional work to reach 120; never write 120 over a true 116, as inflating the figure invalidates the whole record and is easily checked.

## Your variation

Total your `hours.csv`, confirm it is 120+ and tied to your shift logs, then draft your Reflection section: name one specific way your work changed over the four weeks and the evidence (a review comment, a before/after in your handovers) that shows it.

## Workplace note

The residency record is the document a future employer will most want to see, and its value rests entirely on being exactly true — the setting stated plainly, the hours matching the log, the feedback copied criticism and all, every claim indexed to evidence. An analyst whose own record survives a reference check without a single overstatement is demonstrating the one quality a world-class SOC values above any single technical skill: that their word can be trusted completely.
