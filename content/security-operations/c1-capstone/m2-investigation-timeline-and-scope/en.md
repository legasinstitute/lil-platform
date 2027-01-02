---
id: m2-investigation-timeline-and-scope
lang: en
title: "Investigation, timeline and scope"
minutes: 480
outcomes:
  - "Reconstruct an attack across web, process, authentication, DNS and cloud logs."
  - "Build a UTC timeline that converts every clock correctly."
  - "Scope hosts, accounts and infrastructure exactly, with evidence."
  - "Mark every step as observed or assessed, and keep reproducible queries."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** What happened, in order, and how far did it go?

The incident commander needs the full story by the end of the week: the timeline from first contact to the attacker's last action, and the exact scope. No guessing — if a step is assessed rather than seen, say so. This is the heart of the capstone, and the evidence spans the portal, the database, DNS and AWS.

## Before you begin

No worked example for your incident — you drive the investigation. You have the evidence from M1 plus whatever sources `README.txt` lists, and you work across all of them with the skills from S1 (log sources), S2 (DNS tunnelling, beaconing), S4 (scoping, timelines) and S5 (pivoting).

```console
$ ls SOC/CAP/evidence/
README.txt  web-access.log  auth.log  sysmon.jsonl  dns.jsonl  cloudtrail.jsonl  ...
```

The one idea to hold: **reconstruction is pivoting — you follow the attacker from their first action to their last, each finding pointing to the next source to search — and the output is a UTC timeline and an exact scope, with every step marked observed or assessed.** You do not search randomly; you ask the questions an intrusion must answer (how did code run? how did they get root? how did they reach the data? how did it leave? what did they do in the cloud? where is the persistence?) and each answer hands you the next pivot: a stolen key points to where it was reused, an external IP points to which hosts talked to it. Two disciplines make the result defensible: every timestamp converted to one UTC axis (S4 m4), and every scope item carrying the log line that puts it there — and, crucially, the things you checked and ruled *out*.

## Concept

This mission integrates S1, S2, S4 and S5 into one investigation. There is no new technique — the skill is orchestrating them on an unknown case.

### Drive the investigation with questions

A full intrusion must answer a predictable set of questions. Let each answer pivot you to the next source:

| Question | Source to pivot into |
|---|---|
| How did the attacker get code running? | web access/error logs, process creation |
| What did they read or run first? | process (Sysmon), file events |
| How did they become root? | auth log, sudo, the host's sudoers |
| How did they move to another host? | auth log (which credential, from where), process |
| How did data leave, and how much? | DNS (tunnelling), proxy/Zeek bytes, cloud |
| What did they do in the cloud? | CloudTrail (which identity, what it left behind) |
| Where is the persistence? | cron, services, keys, new accounts |

### Build one UTC timeline (S4 m4)

Convert every clock. The web access log is Nairobi local (UTC+3) — subtract three hours. Zeek is epoch seconds. Record each source's clock, and prove any suspected drift against an event two sources both saw.

```sql
-- web access log (local +0300) to UTC
SELECT strptime(ts_local, '%d/%b/%Y:%H:%M:%S') - INTERVAL 3 HOUR AS utc_time, src_ip, request, status
FROM read_csv_auto('SOC/CAP/evidence/web-access.log') WHERE status = 200 ORDER BY 1;
```

The web access log is the one clock you must fix before merging — convert it as you extract:

```sql
-- web access log is Nairobi local (UTC+3): normalise on the way in
SELECT ts_local::TIMESTAMP - INTERVAL 3 HOUR AS utc_time, src_ip, request, status
FROM read_csv_auto('SOC/CAP/evidence/web-access.csv')
WHERE status = 200 ORDER BY utc_time;
```

### Scope exactly, with evidence — and mark observed vs assessed

`scope.csv` lists `type,value,evidence` (host, account, ip, domain, cloud), and every row either cites what you observed or is marked assessed:

```csv
type,value,evidence,basis
host,<portal>,"web shell upload 200 then command executions",observed
account,<deploy>,"private key read from home dir; logon elsewhere as deploy",assessed
host,<static-server>,"appears in logs; only authorised activity",ruled-out
```

Include only what the evidence supports; record what you checked and found **not** in scope. Where you infer a step you did not directly see (e.g. "the key was almost certainly used here"), mark it **assessed**, not observed.

## Watch it done

Again, not your incident — the *method* on a generic case. Wanjiru starts at the earliest confirmed hostile event and pivots outward. A suspicious successful web request points her to the process log, which shows what the web user ran; an odd `sudo` there points her to the host's sudoers and the escalation; a credential read from a home directory points her to the auth logs on *other* hosts, where that credential appears; a burst of long TXT queries points her to the DNS log and a volume estimate; a cloud API call points her to CloudTrail and the identity behind it. Each step goes into the timeline in UTC with its source, and into scope with its evidence line. When a pivot finds nothing new — an external IP that only one host ever contacted — she stops that thread. And when she cannot directly see a step but the surrounding evidence demands it, she writes it as *assessed* and says why, rather than claiming she saw it.

## Lab

1. Write `SOC/CAP/m2/timeline.csv` (`utc_time,host,source,event,attack`) with every key event from first upload to the last persistence action.
2. Write `SOC/CAP/m2/scope.csv` (`type,value,evidence`; types host, account, ip, domain, cloud), including what you checked and ruled out.
3. Keep your queries in `SOC/CAP/m2/queries.md` so the panel can see how you found each event.
4. Run `lil-check soc-cap-m2`.

**Try it yourself:** pick the single most important credential or key in your investigation and follow *only* it — every place it was created, read, and used, in time order. That one pivot chain usually reveals the lateral movement and half the scope, and it is the exact move ("follow the credential") a panel will ask you to walk through in M5.

## Common mistakes

- Searching sources at random instead of pivoting. Let each finding choose the next source; a random sweep misses the chain that connects the stages.
- Leaving the web log in local time. UTC+3 unconverted puts the web stage three hours out of place and makes the story read as impossible.
- Scoping in everything a shared account touched. A service account legitimately touches many hosts nightly; scope only the uses that are abnormal in origin, time or context.
- Not recording what you ruled out. "We checked `nbo-web03` and `nbo-jump01` and found only authorised activity" is part of the scope; silence leaves the commander unsure whether you looked.
- Presenting an assessed step as observed. If you did not see the key used but infer it from what surrounds it, say "assessed" — claiming you saw it is the error that unravels under a panel's questioning.

## Go deeper

Cross-evidence investigation — on-premises *and* cloud — is exactly what intermediate SOC and incident-response roles do every week, and the capstone's breadth (web, process, auth, DNS, CloudTrail) is deliberate: real attackers cross those boundaries, and an analyst who can only read one source loses the thread at the first pivot. The orchestration skill — knowing which source answers which question, and letting findings drive the order — is what distinguishes someone who *has* the S1–S5 techniques from someone who can *use* them together under time pressure.

The observed-versus-assessed distinction is the investigative backbone of everything that follows (the report, the briefing, the defence). Incomplete evidence is normal; encrypted channels, missing logs and rotated retention all leave gaps. A professional does not fill those gaps with confident guesses or with silence — they mark the gap, state what they assess and with what confidence, and keep the observed facts clean. That is what lets the M4 report say "4 GB left (observed from byte counts); the specific records are assessed as exposed because the channel was encrypted" rather than either over-claiming or going quiet.

**Think it through:** you find that the attacker read a private SSH key from a home directory on the portal, and later a successful logon as that user appears on the database server — but the logon source is not in the log you have. Observed or assessed, and how do you write it? *(The key read is observed; the logon on the database server is observed; that the attacker used the stolen key to make that logon is assessed — highly likely, but you did not directly see the source tie them together. You write the two observed facts plainly and the link as "assessed (high confidence): the deploy key read at 01:20 was used for the database-server logon at 01:34, based on the timing and the matching account, though the logon source field is absent." That honesty is what makes the timeline defensible when the panel pushes on it.)*

## Check yourself

1. How should you decide which source to search next?
2. The web access log is in Nairobi local time — what do you do before placing its events?
3. What belongs in scope besides the affected items?
4. When do you mark a timeline step "assessed" rather than "observed"?
5. Why keep your queries in `queries.md`?

**Answers.**
1. Let the last finding pivot you — a stolen key points to where it was reused, an external IP to which hosts contacted it; the evidence chooses the order, not a random sweep.
2. Convert it to UTC by subtracting the +0300 offset, so its events sit correctly against the other sources.
3. What you checked and ruled *out* — the hosts and accounts that appear in the logs but whose activity is authorised/normal — so the commander knows the boundary is deliberate.
4. When you infer a step from surrounding evidence but did not directly observe it (e.g. a stolen key's reuse where the source field is missing); you state it with its confidence.
5. So the investigation is reproducible — the panel (and any reviewer) can see exactly how you found each event, which is what makes the timeline defensible.

## Your variation

Pick the most important credential or key in your case and write its full life in the incident — created/read where and when, used where and when — in time order, marking each step observed or assessed. Then state in one line what that single chain tells you about the scope.

## Workplace note

Investigations at this depth, spanning on-premises and cloud evidence, are the weekly reality of intermediate SOC and incident-response roles. The analyst who pivots deliberately, converts every clock, scopes with evidence (including what was ruled out), and never dresses an assessment up as an observation is doing the work a world-class response team is built on.
