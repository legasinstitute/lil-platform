---
id: m1-brief-triage-and-declaration
lang: en
title: "Capstone brief, triage and declaration"
minutes: 240
outcomes:
  - "Work an unseen incident end to end with no step-by-step guidance."
  - "Triage a mixed queue and recognise one incident across several alerts."
  - "Declare the incident with severity, roles and first actions."
  - "Separate authorised activity from attack using assets and the change calendar."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Capstone — Nairobi, early hours of 3 November

Five alerts fired overnight across Nairobi and AWS, among the usual noise. From now on you are the lead analyst. I will not tell you what happened — the evidence will. Over two weeks you will triage, declare, investigate, scope, detect, hunt, report to management, and defend your work live in front of a panel. This first mission is the first ten minutes of that shift: triage the queue, see the one story inside it, and declare.

## Before you begin

The capstone is unseen by design — there is no worked solution for your specific incident, because the skill being assessed is working one out yourself, as a lead, from the evidence. What this book gives you is the *method* for that, drawn from everything in Sections S1–S6; the answers are yours to find.

```console
$ lil-check seed soc-cap
$ ls SOC/CAP/evidence/
README.txt  assets.csv  changes.csv  ... (read README.txt: the web log is in Nairobi local time)
```

The one idea to hold: **as lead you work from incomplete information under a clock, and your first job is not to solve everything but to separate the one real story from the noise and authorised work, then declare it cleanly.** Five alerts among many is the normal shape of a real intrusion — loud in places, quiet in others, mixed with a nightly backup and an approved change. The method you have learned carries the whole capstone: triage each alert to a verdict with evidence (S4 m1), use the asset list and change calendar to tell authorised from hostile, link the related alerts into one incident, and write a declaration with a matrix-based severity, named roles and first actions (S4 m2). Do that well and the rest of the capstone has a spine.

## How the capstone works

| Mission | Output | Weight |
|---|---|---|
| M1 | triage and incident declaration | 10% |
| M2 | timeline and scope | 20% |
| M3 | detection rules and hunt | 20% |
| M4 | final report and management briefing | 30% |
| M5 | 20-minute live defence | 20% |

**Rules.** Work alone. You may use course notes, documentation and your own earlier work. AI tools may draft text only under your S6 policy; you must disclose any use and you are accountable for every claim.

**The environment**: the customer portal (`nbo-portal01`, PHP), the marketing site (`nbo-web02`), a static server (`nbo-web03`), the customer database (`nbo-db01`, PostgreSQL), the admin jump host (`nbo-jump01`), and AWS (bucket `kfl-nbo-backups`, IAM user `portal-backup`). Evidence and context are in `SOC/CAP/evidence/` — read `README.txt` first (the web log is in Nairobi local time, UTC+3).

**What good looks like**: every claim backed by a log line; decoys recognised; times in UTC; impact measured; clear writing for two audiences.

## Concept

This mission applies Section S4's triage and declaration method to an unseen queue. The method does not change because the incident is unknown — it is *designed* for the unknown.

### Triage each alert (S4 m1)

For every alert: is it **real**? is it **authorised**? how **urgent**? what **next**? Record `alert_id,verdict,priority,action,reason`, with the verdict one of `true_positive`, `benign_true_positive`, `false_positive`.

```csv
alert_id,verdict,priority,action,reason
A-1,true_positive,P1,escalate,"<what the evidence shows>"
A-2,benign_true_positive,P4,close,"authorised by CHG-xxxx in changes.csv"
```

### Use context to tell authorised from hostile

The asset list says what each host is and how critical; the change calendar says what was approved and when. The same event is an attack or a benign true positive depending on *who, from where, and whether a change covers it*:

| Event | Benign if… | Attack if… |
|---|---|---|
| a database dump | the nightly job, by the DB service account, from cron | by another account, off-schedule, after a web compromise |
| an access-key creation | inside a change window, by the named engineer | from an unexpected IP, no change ticket |
| a logon to the jump host | a change covers it, by an admin | part of a chain from a compromised host |

The declaration you write when you link them follows a fixed skeleton — fill every line from evidence, not guesswork:

```markdown
# INC-<id> — <one-line what-and-where>
Severity: SEV-<n> (reason from the matrix: data out? critical system? domain-wide?)
Summary: <attacker path in plain words, first action to last>
Initial scope: <hosts / accounts / IPs you can evidence so far>
Roles: IC <name> | Handler <you> | Scribe <n> | Comms <name>
Next actions:  <time> <action>  owner: <who>   (one per line, each timed)
```

### Link, then declare

Alerts that share a host, an account or a window within the incident are one story — triage them, then link them. The declaration (S4 m2) states **Summary, Severity, Impact, Initial scope, Roles, Next actions**, with severity from the matrix (customer data or backups at risk → SEV-1) and each next action carrying an owner and a time.

**Interactive:** Your first ten minutes as lead — Nairobi, 3 November, 06:10. Five alarms among the noise, and nobody tells you what happened.

## Watch it done

There is no walk-through of *your* incident — that is the point. Instead, watch how Wanjiru approaches *any* unseen queue as lead, on a past case:

She reads `README.txt`, `assets.csv` and `changes.csv` *before* opening a single alert, because context is what turns a scary alert into a benign true positive (or confirms it is not). She triages fast, writing a one-line evidence-based reason for each — "authorised by CHG-1450 in changes.csv" closes one; "pg_dump by a non-service account after a web hit, no change" escalates another. She resists the queue's framing: an alert titled "scanner" is a hypothesis, and she checks the change calendar before believing it. Then she steps back and asks "which of these are the same story?" — and the ones sharing the portal, the database and the attacker's window become one SEV-1 incident, because the customer database and its backups are in play. Her declaration is three paragraphs and a list of timed first actions; it is enough for a commander to act on at 06:10.

## Lab

1. Run `lil-check seed soc-cap`. Read `SOC/CAP/evidence/README.txt`, `assets.csv` and `changes.csv`.
2. Triage `SOC/CAP/queue/alerts.jsonl` into `SOC/CAP/m1/triage.csv` (`alert_id,verdict,priority,action,reason`).
3. Write `SOC/CAP/m1/incident-declaration.md` (**Summary, Severity, Impact, Initial scope, Roles, Next actions**).
4. Run `lil-check soc-cap-m1`.

**Try it yourself:** before triaging, open `changes.csv` alone and list the approved activities and their windows. Then, as you triage, every time an alert matches an approved change, you should be reaching for `benign_true_positive` — and every time one does *not* match but looks like authorised work, that mismatch is your signal to look harder. Getting the change calendar into your head first is what stops you escalating the nightly backup and closing the real dump.

## Common mistakes

- Opening alerts before reading the context files. Without the asset list and change calendar you cannot tell the nightly `pg_dump` from exfiltration, or an approved key rotation from an attacker's.
- Triaging each alert in isolation. Five alerts that share the portal, the database and one window are one incident; missing that understates the severity and leaves part of the attack un-escalated.
- Believing the alert title. "Scanner" or "password spray" is what the rule guessed; the evidence plus context is what decides.
- Leaving the web log in local time in your head. Nairobi is UTC+3; an event you mentally place three hours wrong will break your story before it starts (you convert properly in M2, but note it now).
- A declaration with no timed actions or no severity reason. "It's bad" is not a severity; "SEV-1 — customer database and backups in play" is, and each first action needs an owner and a time.

## Go deeper

The capstone is built like a real shift precisely because the gap between course exercises and the job is *ambiguity*: in an exercise someone tells you what to find, on a shift the evidence is all you get, mixed with noise and authorised work that looks identical to an attack until you check. Learning to be comfortable in that ambiguity — to triage confidently, link decisively, and declare on incomplete information while being honest about what is still unknown — is the single biggest step from junior analyst to lead, and it is what the whole capstone measures.

The triage-then-link move deserves emphasis because it is where leads add value over a queue-clearing junior. Anyone can label forty alerts; a lead sees that five of them are one adversary moving through the environment and declares *that*, at the right severity, before the individual alerts are even all triaged. The cost of getting this wrong is asymmetric in the familiar way — over-linking wastes a little time, while missing a link can leave an active attacker in a system you never scoped — so when alerts plausibly belong together, you link and investigate rather than closing them as separate noise.

**Think it through:** you see a `pg_dump` at 23:15 by the `postgres` account from cron, and a second `pg_dump` at 02:40 by a different account shortly after a suspicious web request. Same command — how do you triage each? *(The 23:15 one is almost certainly the nightly backup: right account (the DB service account), right time, from cron, and likely matching a documented schedule — benign true positive, close with that reason. The 02:40 one is a true positive to escalate: wrong account, off-schedule, and following a web compromise — the same command is benign or hostile entirely on the who/when/context, which is exactly why you read assets and changes first. Triaging "pg_dump" as one thing would either cry wolf on the backup or, worse, wave through the exfiltration.)*

## Check yourself

1. Why read the context files before opening any alert?
2. The web access log is in Nairobi local time. How do you get UTC?
3. A `pg_dump` at 23:15 by `postgres` from cron is most likely what?
4. A `CreateAccessKey` during an approved change window, by the named engineer, for the expected identity — which verdict?
5. Why link related alerts before declaring?

**Answers.**
1. Because the asset list and change calendar are what distinguish authorised activity (the nightly backup, an approved key rotation) from an attack; without them you misjudge verdicts.
2. Subtract three hours (the +0300 offset) from the logged local time — use the offset shown in each line.
3. The nightly backup — right account, right time, from cron; a benign true positive.
4. Benign true positive — it is real but authorised.
5. Because several alerts are usually one adversary moving through the environment; linking them gives the true severity and ensures the whole attack, not just pieces of it, is escalated and scoped.

## Your variation

Before you triage, write the list of approved activities and their windows from `changes.csv`, then state which *kinds* of alert you therefore expect to be benign true positives tonight — and why any matching event that falls outside those windows should still make you look harder rather than close it.

## Workplace note

The capstone is deliberately built like a real shift — incomplete information, noise, a clock, and people who need answers — so treat it as your first incident as a lead. The habits it rewards (context first, evidence-based verdicts, link before you declare, honest severity) are exactly the ones that mark out an analyst ready to be trusted with a real one at a world-class organisation.
