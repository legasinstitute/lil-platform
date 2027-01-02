---
id: m1-alert-triage
lang: en
title: "Alert triage"
minutes: 180
outcomes:
  - "Triage alerts quickly and consistently: verdict, priority, action, reason."
  - "Use context (assets, users, change calendar) to separate real attacks from noise and from authorised activity."
  - "Escalate every true positive without delay and record why."
  - "Link related alerts into one story instead of closing them one by one."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** The overnight queue

Forty alerts came in overnight across all four offices. Most will be noise; a few will not. Work through the queue, decide each one, and escalate anything real before the morning shift starts. Write down your reason for every decision — the next analyst, and any auditor, must be able to follow it. And watch for alerts that belong together: four small alarms can be one intrusion.

## Before you begin

The lab seeds a realistic overnight queue plus the context files a SOC actually triages against. You work in whatever you like (a spreadsheet, DuckDB, or by hand) and record your decisions in a CSV.

```console
$ lil-check seed soc-s4
$ ls SOC/S4/queue/ SOC/S4/queue/context/
alerts.jsonl
assets.csv  users.csv  change-calendar.csv
```

The one idea to hold: **triage is a fast, four-question decision — not an investigation — and its output is a defensible verdict, not a hunch.** For every alert you ask: did it really happen (or did the rule misfire)? was it authorised (a scan under a change ticket is real but benign)? how urgent? and what next? Context is what turns guessing into deciding: the asset list says what the machine is, the user list says who the account is, and the change calendar says what was authorised and when. Two more habits separate a good analyst from a slow one — never close a possible attack just to clear the queue, and always look for alerts that are really one story, because an intrusion usually trips several alarms at once.

## Concept

**Triage** is a quick, structured decision per alert. For each one, answer four questions:

1. **Is it real?** Did the behaviour the rule describes actually happen? If not, it is a **false positive** (FP) — the rule fired on something else.
2. **Is it malicious?** It happened, but was it authorised? A real, authorised event (the vulnerability scanner scanning; a joiner added to a group under a change ticket) is a **benign true positive** (BTP).
3. **How urgent?** Priority from impact × confidence: **P1** act now, **P2** within the hour, **P3** today, **P4** close or tune.
4. **What next?** Close with a reason, tune the rule, ask the owner, or **escalate** to an incident.

### The verdicts used at KFL

| Verdict | Meaning | Typical action |
|---|---|---|
| true_positive | malicious or unauthorised activity happened | escalate, contain |
| benign_true_positive | activity happened and is authorised | close, consider a tuning filter |
| false_positive | activity did not happen as the rule assumes | close, tune the rule |

### Context sources

The **asset list** (what the machine is, who owns it, how critical); the **user list** (role, privilege, normal behaviour); the **change calendar** (approved work and its window). A quick look at the context files turns a scary alert into a verdict:

```text
assets.csv:   10.10.5.5,scanner-01,"authorised vuln scanner",critical=no
change-cal:   CHG-3310,2027-11-03 02:00-04:00,"weekly auth scan from 10.10.5.5"
users.csv:    i.sesay,Freetown,"changed password 2027-11-03"
```

An alert inside an approved change window, by the named owner, doing what the change describes, is usually BTP. Outside the window, or doing more than the change says, it is not.

### Rules of thumb

- Never close a real attack to clear the queue. In doubt, escalate *with your doubt written down*.
- Group related alerts: four alerts on Freetown hosts within two hours, sharing an account, are one story.
- Priority depends on the asset: a critical server or a domain controller raises it.
- A reason is evidence, not opinion: "10.10.5.5 is the authorised scanner (assets.csv)", not "looks fine".

**Interactive:** One alert, four questions. "Password spray against domain" — twelve failures. Three context files answer it in five minutes.

## Watch it done

Wanjiru opens **A-4xxx "Password spray against domain"** on FNA-DC01: 12 failures, all for `i.sesay`, from `10.20.1.66`. A spray tries *many* accounts; this is one. `users.csv` shows `i.sesay` changed her password that day.

> verdict `false_positive`, P4, close. Reason: "single account, own laptop, right after a password change; rule counts failures not distinct accounts — tuning ticket raised."

The next alert, **"MFA push fatigue"** for `m.kamara` from `185.220.101.44` — 23 prompts, then approved at 02:24. Nothing in the change calendar, a foreign IP, a finance manager.

> verdict `true_positive`, P1, escalate.

Then she notices three more Freetown alerts in the same window sharing that account and links them — the start of an incident, not four separate closes. Her `triage.csv` makes each decision auditable, one line per alert:

```csv
alert_id,verdict,priority,action,reason
A-4021,false_positive,P4,close,"single account i.sesay, own laptop, after password change (users.csv)"
A-4022,benign_true_positive,P4,close,"authorised scan by 10.10.5.5 (assets.csv), CHG-3310"
A-4023,true_positive,P1,escalate,"MFA fatigue m.kamara from 185.220.101.44; no change; finance"
A-4024,true_positive,P1,escalate,"linked to A-4023: LSASS access on FNA-FIN-02, same window"
```

Every reason cites a file or an observation, never "looks fine".

## Lab

1. Run `lil-check seed soc-s4`. Open `SOC/S4/queue/alerts.jsonl` and the context files in `SOC/S4/queue/context/`.
2. Triage all **40 alerts** into `SOC/S4/m1/triage.csv` with columns `alert_id,verdict,priority,action,reason`. Verdict is one of `true_positive`, `benign_true_positive`, `false_positive`; priority P1–P4.
3. Every true positive must be **P1 or P2** with an action that escalates or contains.
4. Note which alerts belong together, and which rules need tuning, in `SOC/S4/m1/notes.md`.
5. Run `lil-check soc-s4-m1`.

**Try it yourself:** before opening a single alert, write your **order of work** at the top of `notes.md` — which alerts you will open first and why (hint: critical assets, privileged accounts, and anything that looks like data leaving). Triage in that order, then check afterwards whether your plan surfaced the P1s first or buried them behind noise.

## Common mistakes

- Reading the rule title as the verdict. "Password spray" is what the rule *thinks*; twelve failures on one account after a password change is a false positive — the title is a hypothesis, not a finding.
- Closing a true positive to keep the queue short. The queue is not the goal; a missed P1 is the failure that ends careers, and "I was busy" is not a defence.
- A reason that is an opinion. "Looks fine" tells the next analyst nothing; "10.20.1.66 is i.sesay's laptop (assets.csv), password changed today (users.csv)" is evidence they can check.
- Treating every alert as independent. Four alarms sharing an account in a two-hour window are one intrusion; triaging them separately loses the story and the severity.
- Ignoring the change calendar. The scanner hammering the network at 02:00 is terrifying until you see the approved change ticket — and authorised-but-noisy is a BTP with a tuning note, not an escalation.

## Go deeper

Triage speed *and* consistency are usually the first things a SOC manager measures in a new analyst, because the queue never empties and the cost of a wrong close is asymmetric: a wrongly-escalated false positive wastes an hour, a wrongly-closed true positive can cost the company everything. That asymmetry is why "when in doubt, escalate with your doubt written down" is the standing rule — escalation is reversible, a silent close of a real attack is not.

The verdict taxonomy (TP / BTP / FP) is more than bookkeeping: each verdict routes to a different fix. A false positive means *tune the rule*; a benign true positive means *the rule is right but needs a filter or a change-calendar check*; a true positive means *escalate*. Mislabelling them sends the fix to the wrong place — tuning a rule that was actually catching a real (benign-authorised) event, for instance, can blind you to the unauthorised version of the same behaviour later.

**Think it through:** an alert fires for `svc-backup` logging on to a file server at 01:00. The change calendar shows nothing, but the asset notes say `svc-backup` runs the nightly backup at 01:00 from the backup server. BTP or TP? *(It depends on one detail the alert alone does not give you: where did it log on from? At 01:00 from the backup server, it is the expected nightly job — a benign true positive, close with that reason. At 01:00 from a finance laptop, it is the same account doing something it never does — a true positive to escalate. "svc-backup logged on" is not the question; "from where, when, and is that its normal pattern?" is.)*

## Check yourself

1. What four questions does triage answer for each alert?
2. An alert inside an approved change window, by the named owner, doing what the change describes — which verdict?
3. The rule says "password spray" but one account failed 12 times on its own laptop. Which verdict, and why?
4. You are unsure whether an alert is malicious. What do you do?
5. Why is linking related alerts as important as the individual verdicts?

**Answers.**
1. Is it real? Is it malicious (or authorised)? How urgent (priority)? What next (close/tune/ask/escalate)?
2. Benign true positive — it happened and it was authorised.
3. False positive — a spray targets many accounts; one account failing repeatedly (after a password change) means the rule fired on something that is not a spray.
4. Escalate with your doubt written down — never close a possible attack without evidence, because an escalation is reversible and a silent close is not.
5. Because an intrusion usually trips several alarms; triaging them separately loses the single story, understates the severity, and can leave part of the attack un-escalated.

## Your variation

Your shift has 40 alerts and 60 minutes. Write your order of work before you start — which alerts you open first and why — then, after triaging, state in two sentences whether your plan found the P1s first and what you would change next time.

## Workplace note

Triage is the daily reality of SOC work, and how you do it is what a manager sees first: fast, consistent verdicts backed by evidence-based reasons, no true positive left in the queue, and related alerts drawn together into one story. Clear reasons are also what protect you — when a closed alert is reviewed months later, a documented, checkable reason is the difference between sound judgement and a lucky guess.
