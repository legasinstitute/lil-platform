---
id: m0-onboarding-to-the-kfl-soc
lang: en
title: "Onboarding to the KFL SOC"
minutes: 240
outcomes:
  - "Work to a SOC's rules of engagement, shift pattern and escalation matrix."
  - "Use a shared context file and handovers to keep continuity across shifts."
  - "Understand how the residency is assessed and recorded."
  - "Start and maintain an accurate hours log from day one."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Welcome to the SOC rota

For the next four weeks you are a Tier 1/2 analyst in the KFL Security Operations Centre. Real-world rhythm: shifts, queues, handovers, check-ins, a weekly incident and a weekly improvement. Read the runbook below before your first shift on Monday, start your hours log today, and come to the first check-in with questions.

## Before you begin

The residency is the course's closing project: four weeks of supervised SOC work, assessed like a job. This onboarding mission sets up the rules you will work to and the record you will keep throughout.

```console
$ lil-check seed soc-res
$ head -5 SOC/RES/context.md
# KFL SOC context — approved changes, special situations, environment facts
CHG-2001: approved mail forwarding for legal counsel (kfl.example -> ext-counsel.example)
SIM-12: phishing simulation running this week (Finance + Operations)
```

The one idea to hold: **a SOC runs on rules of engagement, priority order, escalation and handovers — and the residency is graded on how reliably you work to them, not only on getting the right answer.** The difference between the capstone and the residency is continuity: here you work a queue across five shifts a week, hand over cleanly so the next analyst loses nothing, check the shared context file before treating anything as authorised, and escalate within a defined matrix. You investigate read-only and *recommend* containment in writing for the shift lead to approve. Get the rhythm right — context first, priority order, never drop a P1, clean handovers, honest hours — and the four incidents become manageable; ignore it and even correct findings arrive late or get lost between shifts.

## The residency

The Enterprise Residency is four weeks of supervised SOC work. By default it runs in the **simulated KFL SOC**: a fictional enterprise with its own offices, an acquired company, cloud accounts, alerts, incidents and people, supervised by LIL tutors acting as shift leads. Where LIL has a signed agreement with a host organisation, some learners may instead (or also) complete supervised work there; host places are announced only when confirmed, and the same record format is used.

## SOC runbook (summary)

| Topic | Rule |
|---|---|
| Shift | about 6 hours, Monday to Friday; log on/off times in your hours log |
| Queue order | P1 first, then by severity and age; never leave a P1 unacknowledged at handover |
| Escalation | P1 to the shift lead immediately (declare if SEV-1/2 criteria met); P2 within the hour |
| Sensitive cases | HR-related/insider cases to the shift lead only, never in open channels |
| Rules of engagement | investigate read-only; containment is *recommended in writing* and approved by the shift lead |
| Context | `SOC/RES/context.md` lists approved changes and environment facts — check it for anything that looks authorised |
| Handover | every shift ends with open items, owner, next step, and what the next analyst must watch |
| Confidentiality | treat residency data as confidential, even though it is fictional — this is practice for real workplaces |

## Assessment

Each week: `lil-check soc-res-wN` (triage, shift log, incident, detection) plus a tutor review of judgement and professionalism. At the end: the **residency record** (Mission 5) with at least 120 logged hours, signed off by your supervisor.

## Concept

### The shared context file

`SOC/RES/context.md` is the SOC's memory — approved changes (a mail-forwarding rule, a region that went live), simulations in flight, and environment facts. Before you escalate anything that could be authorised, you check it. An alert that matches an approved change is a **benign true positive**; one that does not is a lead. Skipping this step is how analysts escalate the phishing simulation or close the real compromise.

### The handover

A handover is continuity in writing. At the end of every shift:

```markdown
## Day 1 — handover
Open items:
- INC candidate: f.mensah mailbox rule — WATCH, investigating, next: confirm forwarding target (owner: you)
- A-2231 P2 unresolved — next: check change calendar for CHG-2001 (owner: next analyst)
Nothing else P1/P2 open.
```

The next analyst must be able to pick up your open items without asking you. "Never leave a P1 unacknowledged at handover" is the one rule that is never bent.

### Rules of engagement

You investigate with **read-only** access and **recommend** containment in writing; the shift lead approves and executes. This mirrors real SOCs, where a Tier 1/2 analyst does not unilaterally isolate a production host — and it is also the safe default for a learner. A recommendation reads: "Recommend isolating hc-srv01 with EDR (preserves memory), blocking 198.51.100.150, and disabling the Administrator session — shift lead approval requested."

### The hours log

```csv
date,start_utc,end_utc,hours,activity
2027-11-03,06:00,09:00,3.0,"onboarding: read runbook and context, started log"
```

The record at the end must total **at least 120 hours** and match this log exactly. Start it today.

## Watch it done

Wanjiru walks a new analyst through their first hour, not an incident. She opens `context.md` first and reads it aloud: the approved forwarding rule, this week's phishing simulation, the region that went live. "Half your escalations this month would be wrong if you skipped this," she says. Then she shows a good handover from the previous shift — open items, owners, next steps, one line flagging a P2 to watch — and a bad one ("busy night, see you tomorrow") and asks which one lets her start work immediately. Finally she opens an hours log and logs the onboarding session while it is fresh: "Log it as you go; reconstructing 120 hours from memory at the end is how records become inaccurate, and an inaccurate record is worse than none because an employer will check it."

## Lab

1. Run `lil-check seed soc-res` and read `SOC/RES/context.md`.
2. Create `SOC/RES/record/hours.csv` (`date,start_utc,end_utc,hours,activity`) and log this onboarding session.
3. Write down three questions for your shift lead's first check-in (in `SOC/RES/record/check-in-questions.md`).

Good first-check-in questions are specific and about *how this SOC works*, for example:

```text
1. Which alert sources are noisiest right now, and are any known-bad tunings in progress?
2. For a suspected insider case, exactly who do I loop in, and in which channel?
3. What's the threshold for waking you vs. holding to the morning handover?
```

**Try it yourself:** read `context.md` and, for each approved change or simulation in it, write the one kind of alert it will make look suspicious this month (e.g. "CHG-2001 → a mail-forwarding alert for the counsel domain"). Keep that list beside you all four weeks; it is the single fastest way to avoid escalating authorised work, which is the most common onboarding mistake.

## Common mistakes

- Escalating before checking `context.md`. The approved change or the simulation is usually the explanation; not checking first wastes the shift lead's time and erodes trust in your escalations.
- A vague handover. "See notes" or "quiet night" forces the next analyst to start from nothing; name the open items, owners and next steps.
- Leaving a P1 at handover without a named owner. This is the one unbreakable rule — a dropped P1 is how real breaches run unattended overnight.
- Taking containment action yourself. You recommend in writing; the shift lead approves and acts. Acting unilaterally breaks the rules of engagement (and, in a real SOC, possibly the law or the business).
- Reconstructing hours at the end. Log as you go; a record that does not match reality fails on accuracy, the most heavily weighted criterion.

## Go deeper

The residency is assessed like a real job because the gap between "can investigate" and "can hold a seat on a rota" is exactly the professional rhythm this mission sets up: reliability across shifts, clean handovers, discreet handling of sensitive cases, and graceful response to feedback. Employers hiring junior analysts screen for these as hard as for technical skill, because a brilliant investigator who drops P1s at handover or freelances containment is a liability; a solid investigator who is reliable, communicates clearly and takes correction well is hireable on day one.

The read-only-plus-recommend rule of engagement is worth internalising beyond the residency, because it is how most real SOCs actually run for Tier 1/2: the analyst's product is an evidenced recommendation, and a named authority approves and executes consequential actions. This is not a limit on your value — it is the division of responsibility that lets a SOC move fast safely, and learning to write a crisp, justified containment recommendation (what, why, in what order, what it preserves) is a more valuable skill than knowing which button isolates a host.

**Think it through:** it is the end of your shift, you have a strong lead that an account is compromised but have not confirmed it, and the next analyst is about to take over. What do you do? *(You do not close it, and you do not silently leave it — you hand it over explicitly as an open item: "WATCH/investigating — f.mensah possible account takeover; evidence so far: suspicious sign-in from a foreign IP; next step: confirm whether an inbox-rule was created; owner: next analyst; escalate to shift lead if confirmed." If it meets P1 criteria, you also make sure the shift lead is aware before you log off. The rule is never to drop a P1 and never to leave a lead to evaporate between shifts — continuity in writing is the whole point of a handover.)*

## Check yourself

1. What must you check before treating an alert as authorised?
2. A P1 alert is still open at the end of your shift. What do you do?
3. Who performs containment during the residency, and what is your role?
4. How should an insider/HR-related case be handled?
5. Why log your hours as you go rather than at the end?

**Answers.**
1. `SOC/RES/context.md` — approved changes, simulations and environment facts; a matching alert is a benign true positive, a non-matching one is a lead.
2. Hand it over explicitly to a named person (and ensure the shift lead is aware if it meets P1/SEV criteria) — never close it or leave it unacknowledged.
3. The shift lead approves and executes containment; your role is to investigate read-only and recommend containment in writing.
4. Discreetly — to the shift lead only and through the HR route, never in open channels or with the user.
5. Because reconstructing 120 hours from memory produces an inaccurate record, and accuracy is the most heavily weighted criterion (an employer will check it).

## Your variation

Read `context.md` and write, for each approved change or simulation, the one alert type it will make look suspicious this month. Then write the three questions you would ask your shift lead at the first check-in, and why each matters.

## Workplace note

The residency is assessed like a real job — reliability, judgement, clean handovers, discreet handling of sensitive cases, and how you respond to feedback — not only correct answers. Starting with a clear grasp of the rules of engagement, the escalation matrix and the habit of an honest, as-you-go hours log is exactly how a new analyst earns trust in a world-class SOC in their first week.
