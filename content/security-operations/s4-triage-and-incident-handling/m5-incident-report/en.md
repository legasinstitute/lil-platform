---
id: m5-incident-report
lang: en
title: "The incident report (Module S4 proof)"
minutes: 240
outcomes:
  - "Write an incident report readable by executives and defensible by technicians."
  - "State impact measured from evidence, and a blameless root cause."
  - "Give prioritised recommendations and lessons learned."
  - "Write the same summary twice, for two very different audiences."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S4 proof — the Freetown report

The incident is contained. The CFO, the insurer and the post-incident review need the report by Friday. It must be readable in two minutes by an executive and defensible line by line by a technician. Impact measured, not guessed; root cause a chain of control failures, not a person to blame. This is your Module S4 proof.

## Before you begin

This mission is a **project** that assembles everything from Missions 1–4 — the triage, the declaration, the scope, the timeline — into one written report. You reuse the timeline CSV from Mission 4 and measure the data volume from the evidence.

```console
$ head -3 SOC/S4/m4/timeline.csv
utc_time,host,source,event,attack
2027-06-06T02:11:00Z,FNA-VPN,vpn,"first MFA push to m.kamara",T1621
```

The one idea to hold: **the incident report is the work product that leaves the SOC — and it must serve two readers at once, the executive with two minutes and the technician who will check every line.** That is why the structure front-loads a jargon-free executive summary and then backs every claim with evidence, measured numbers and a UTC timeline. Two disciplines make or break it: impact is *measured* (sum the bytes that actually left), never guessed from file counts; and root cause is a *blameless chain of control failures* (MFA without number matching, an over-privileged service account, no detection for the exfiltration tool), not "the user who approved the prompt." Write it that way and the report drives real fixes; write it as blame and guesswork and it drives nothing but resentment.

## Concept

### Structure

1. **Executive summary** (half a page): what happened, impact, whether it is over, the three most important recommendations. No jargon.
2. **Timeline**: the key events in UTC (from Mission 4), with the full CSV attached.
3. **Scope**: affected hosts, accounts, data and external infrastructure — and what was checked and found **not** affected.
4. **Root cause**: the chain of weaknesses that allowed it, not a person to blame.
5. **Impact**: data affected (what, how much, whose), systems and downtime, legal and regulatory implications. Data volume is **measured**, not guessed — sum the bytes sent to the attacker.
6. **Actions taken**: containment, eradication and recovery, with times.
7. **Recommendations**: prioritised, each with owner, effort and the risk it reduces; quick wins first.
8. **Lessons learned**: what worked, what did not (detection, response, communication), and what changes.

**Writing well**: facts with sources; **confirmed vs assessed vs unknown** kept separate; consistent UTC times; no blame; numbers with units.

**Blameless review.** People acted on the information and tools they had. The question is which *controls and processes* failed, so they can be fixed — not who clicked.

**Interactive:** One report page, three readers: the CEO with two minutes, the lawyer with questions, and you in a year's time.

## Watch it done

Wanjiru's **root cause**: "The attacker obtained `m.kamara`'s password (route not yet confirmed) and generated 23 MFA push requests until one was approved. Push approval without number matching allowed this. From FNA-FIN-02 the attacker dumped credentials, including `svc-backup`, which is allowed to log on from any machine. No detection existed for `rclone` or for large uploads to new destinations." — a chain of control failures, each one a fixable recommendation, and no individual blamed.

Her **impact** is measured, not guessed — one query sums the bytes that actually left:

```sql
SELECT round(sum(orig_bytes)/1e9, 1) AS gb_out
FROM read_json_auto('SOC/S4/incident/zeek-conn.jsonl')
WHERE "id.resp_h" = '203.0.113.140';
-- 4.4 GB, confirmed against the Lagos firewall export
```

So she writes: "4.4 GB was sent to `203.0.113.140` between 03:02 and 03:49 UTC — the sum of bytes in the Zeek `conn.log`, confirmed against the firewall." A measured number with its source and a confirming second source, not "a lot of files." Her executive summary is four sentences an MD can act on:

```text
Overnight an attacker used a staff VPN account to reach our Freetown finance systems
and copied about 4.4 GB of data, including payroll files, to an external server.
We have contained the incident: the attacker is cut off and the affected systems isolated.
Personal data was exposed, so we recommend (1) immediate legal review of notification
duties, (2) keeping the ERP offline until rebuilt, and (3) a company-wide MFA hardening.
```

## Lab: Module S4 proof

1. Write `SOC/S4/proof/incident-report.md` with all eight sections (**900 words or more**).
2. **Measure** the data volume from the evidence and state it in GB (with the source).
3. Name the **ATT&CK techniques** used across the incident.
4. Keep `SOC/S4/m4/timeline.csv` passing its check.
5. Run `lil-check soc-s4-proof`, then submit for tutor review against the S4 rubric.

**Try it yourself:** write the executive summary, then write it again in **100 words for a board slide** — same facts, same three recommendations, half the words and none of the jargon. Put both in the report. The second version is the harder one, and the skill it proves (saying the true thing briefly to non-technical decision-makers) is the one that gets analysts promoted.

## Common mistakes

- Guessing the data volume. "Thousands of files" or "it looked like a lot" is indefensible; sum the bytes that left and cite the source (and, ideally, a second source that confirms it).
- A root cause that names a person. "The user approved the MFA prompt" stops the learning dead; "MFA push was enabled without number matching" is the same event framed as a fixable control, and it is the truth that matters.
- An executive summary full of jargon. If the CFO cannot read it in two minutes without a glossary, it has failed its most important reader; the technical detail belongs in the later sections.
- Recommendations with no owner or priority. "Improve MFA" is a wish; "Enable MFA number matching (IT, 1 day, removes the push-fatigue path) — this week" is an action someone can be held to.
- Blurring confirmed, assessed and unknown. Writing an assessment as a fact ("the attacker stole payroll data") when you can only confirm the folder left erodes trust the moment one such claim turns out wrong; label each.

## Go deeper

The incident report is the artifact that travels furthest from the SOC — to the CFO, the insurer, outside counsel, sometimes a regulator — and it is judged by people who will never read a log. That is why the two-audience discipline is not a nicety: the executive summary earns the report a hearing, and the evidence-backed body earns it credibility under challenge. The report that only a technician can read gets ignored by decision-makers; the one that only an executive can read gets demolished by the insurer's forensic reviewer. You need both, in one document, which is exactly what the "write the summary twice" exercise trains.

Blameless root cause is a cultural practice with a hard practical payoff: in organisations where incident reports name and shame, people hide mistakes, near-misses go unreported, and the same control failure recurs. Where reports describe control and process failures instead, people surface problems early and the controls actually get fixed. The discipline is not softness — it is precisely because you want the real cause fixed that you frame it as a system failure, since "MFA lacked number matching" is fixable and "Mary was careless" is not.

**Think it through:** your draft says "the attacker stole the payroll files." You can confirm a 4.4 GB upload to the attacker's server and that the copied folder *contained* payroll files, but the upload was encrypted so you cannot prove which files were in those bytes. How should the report state the impact? *(Separate confirmed from assessed: confirmed — 4.4 GB was uploaded to 203.0.113.140 (measured, Zeek + firewall), and the accessed folder contained payroll files with names and bank details. Assessed — because the upload was encrypted, you cannot confirm the specific files transferred, so you assess with appropriate confidence that payroll data was exposed and treat it as such. The decision (notify, act) follows from treating the exposure conservatively, while the report never claims as fact something the evidence cannot show.)*

## Check yourself

1. How should data volume be stated in an incident report?
2. What does a blameless root cause describe, and why?
3. What must each recommendation include to be actionable?
4. Why must the report serve two audiences, and how does its structure do that?
5. Why keep "confirmed", "assessed" and "unknown" visibly separate?

**Answers.**
1. Measured from the evidence (sum the bytes that left), stated with units and its source — not estimated from file counts or left vague.
2. The chain of controls and processes that failed (e.g. MFA without number matching, an over-privileged service account), because those are fixable, whereas blaming a person stops the learning and does not prevent recurrence.
3. An owner, the effort required, and the risk it reduces — with quick wins prioritised first — so someone can act on it and be held to it.
4. Because the report leaves the SOC for executives (who act on the summary) and technical reviewers/insurers (who check every line); the structure front-loads a jargon-free summary and backs it with an evidence-rich body.
5. Because presenting an assessment or an unknown as a confirmed fact destroys the report's credibility the moment one such claim is wrong; labelling each keeps the document honest and defensible.

## Your variation

Write the executive summary a second time in **100 words** for a board slide — same facts and same three recommendations, no jargon — and state in one line why the shorter version is the harder one to write well.

## Workplace note

The incident report is the work product that reaches executives, insurers and regulators, so a clear one — measured impact, blameless root cause, prioritised and owned recommendations, readable by a board and defensible by a forensic reviewer — is both the close of the incident and one of the strongest portfolio pieces an analyst can show. Being trusted to write it is how analysts are trusted with real incidents.
