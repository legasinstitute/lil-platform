---
id: m3-detections-and-hunt
lang: en
title: "Detections and hunt"
minutes: 360
outcomes:
  - "Write tested Sigma rules for several stages of an attack across log sources."
  - "Keep false positives low against the real evidence."
  - "Hunt for persistence the alerts did not show."
  - "Answer the panel question: what would have caught this earlier?"
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Never again by surprise

Only five alerts fired, and nothing fired for the cloud backup download or the persistence. Write detections that would have caught this attack earlier, test them against the evidence so they do not drown us in noise, and hunt for anything the alerts missed. The panel always asks: what would have caught this sooner?

## Before you begin

You apply Section S3 (Sigma, testing, tuning) and Section S5 (hypothesis-driven hunting) to *your* incident. The test data is the real evidence, including the authorised activity that must not fire.

```console
$ ls SOC/CAP/evidence/   # your rules are tested against these
sysmon.jsonl  auth.log  dns.jsonl  cloudtrail.jsonl  ...
```

The one idea to hold: **turning an incident into tested detections and hunting for what the alerts missed is how a SOC gets better after every incident — and it is graded on precision, not just coverage.** You write rules for several stages of *this* attack across different log sources, but each must be tested against the real evidence so that the nightly backup, the admin's `sudo`, the mail server's TXT lookups and the approved key rotation do **not** fire (S3 m3/m4). Then you hunt with a hypothesis (S5): the attacker had a stolen key and root on one host, so where *else* could they have gone — and you prove or disprove it across the fleet. Coverage without precision is a rule nobody can use; a hunt without a hypothesis is a fishing trip.

## Concept

This mission integrates S3 (detection-as-code) and S5 (hunting). No new technique — the skill is producing precise detections and a disciplined hunt from an incident you investigated.

### Cover several stages, across sources

Write rules for at least four attacker behaviours spanning at least two log sources. A full intrusion offers many candidates:

| Behaviour | Source |
|---|---|
| a `sudo` shell-escape (e.g. `find ... -exec`) | process creation |
| a database dump by a non-service account | process creation |
| a cron job piping a download to a shell | process / file |
| DNS tunnelling (long TXT queries to one domain) | dns |
| cloud key creation from a new IP | CloudTrail |
| object downloads from a bucket by a new IP | CloudTrail |
| SSH from a web server to an internal host | auth |

### Test for precision against the real evidence

Every rule is tested so the *authorised* look-alikes stay silent (S3 m3). A `pg_dump` rule must exclude the nightly `postgres` job narrowly:

```yaml
title: Database Dump by a Non-Service Account
logsource: {product: linux, category: process_creation}
detection:
  selection: {Image|endswith: '/pg_dump'}
  filter_backup: {User: 'postgres', ParentImage|endswith: '/cron'}
  condition: selection and not filter_backup
level: high
```

### Hunt for what the alerts missed (S5)

State a hypothesis, then test it:

> If the attacker reused the stolen `deploy` key, we will see `sshd` "Accepted publickey for deploy" on other servers, sourced from the compromised host.

```sql
SELECT host, src_ip, time FROM read_json_auto('SOC/CAP/evidence/auth.jsonl')
WHERE event = 'Accepted publickey' AND user = 'deploy' ORDER BY time;
```

Write the hypothesis before you query, in the testable form from Section S5:

```text
Hypothesis: if the attacker reused the deploy key, sshd "Accepted publickey for deploy"
            appears on OTHER hosts, sourced from the compromised portal.
Data: auth logs, all hosts, incident window + 48h.
Test: the query above. Outcome: prove (list hosts) or disprove (documented not-found).
```

A hunt ends with findings (or a documented "not found"), new indicators, and new detections.

## Watch it done

The method, not your answers. Wanjiru takes the attack she investigated and, stage by stage, asks "could a rule have caught this, and would it have been precise?" For the database dump she writes the narrow rule above and tests it: it catches the hostile dump and stays silent on the nightly backup — precision confirmed before it ships. For the cloud stage, she notes that *nothing* fired on the backup download, writes a CloudTrail rule for object reads from a new IP, and tests it against the normal access pattern. Then she hunts: the attacker held a stolen key and root on one host, so her hypothesis is key-reuse elsewhere — she queries `sshd` accepted-publickey events for that user across the fleet and finds a logon (and a cron persistence) on a host no alert ever mentioned. Each rule lands in the S3-style repository with its test; the hunt finding becomes both a new scope item and a new rule.

## Lab

1. Put **three or more** Sigma rules in `SOC/CAP/rules/` (with tests and runbooks, as in S3, if you have time — they count in the report).
2. Write `SOC/CAP/m3/hunt.md`: hypothesis, queries, findings.
3. Run `lil-check soc-cap-m3`.

**Try it yourself:** before writing any rule, list the stages of your attack and mark which ones a detection actually fired on. The stages with *no* alert — very often the cloud download and the persistence — are where your new rules add the most value, because they are the gaps that let this attack run quietly. Write rules for the gaps first.

## Common mistakes

- Rules that alert on every instance of a behaviour. A `pg_dump` rule with no narrow exclusion for the nightly backup is noise; test against the real authorised activity and tune until it is silent on it.
- Covering only the loud stages. The stages that *didn't* alert (cloud download, persistence) are exactly where new detections matter most; cover the gaps, not just the easy hits.
- A hunt with no hypothesis. "Look around for more bad stuff" is not a hunt; "the stolen key was reused on other servers — here is the query" is.
- Not testing the rules. An untested rule that looks right may never fire (a field-name bug) or fire constantly; the evidence is your test set.
- Forgetting to feed the hunt finding back. A persistence you find by hunting must become a scope item *and* a detection, or you will rediscover it next time.

## Go deeper

"What would have caught this sooner?" is the question that separates a SOC that improves from one that merely survives each incident — and a panel asks it because the honest answer reveals whether you understand your own detections' gaps. The valuable insight is usually uncomfortable: the stages that fired no alert (often the cloud and the persistence) are the ones the attacker could repeat tomorrow undetected, so the most important rules you write are for the quiet stages, not the loud ones that already alerted.

Precision is graded as hard as coverage because an imprecise rule is worse than no rule — it trains analysts to ignore the category, so the next real hit is missed in the noise (S3 m4). This is why the capstone tests your rules against the *actual* authorised activity in the evidence: a rule that catches the hostile `pg_dump` but also screams on every nightly backup has not made the SOC safer, it has made it louder. Demonstrating that your rules fire on the attack and stay silent on the authorised look-alikes is the proof a panel respects.

**Think it through:** your CloudTrail rule for "object download from a new IP" catches the attacker's backup theft — but also fires on a legitimate analytics job that reads the bucket from a cloud provider's changing egress IPs. Is the rule wrong, and what do you do? *(The rule's idea is right — the backup download fired no alert and should — but "new IP" alone is too broad given a legitimate job with rotating egress addresses. You tune narrowly (S3 m4): scope the rule to the bucket and object-read pattern the attacker used, exclude the analytics job by its identity/role rather than by IP, and retest to confirm it still catches the theft with the analytics job silent. You do not widen-block or drop the rule; you make the filter specific and document its blind-spot, exactly as detection tuning demands.)*

## Check yourself

1. How many behaviours and sources should your detections cover, and why across sources?
2. Why must a `pg_dump` rule exclude the nightly backup narrowly rather than ignore the database server?
3. Why write a CloudTrail rule for object downloads from a new IP?
4. What makes a hunt a hunt rather than a look-around?
5. Where do the stages that fired no alert fit in your detection priorities?

**Answers.**
1. At least four behaviours across at least two sources — because a real attack crosses process, auth, DNS and cloud, so single-source coverage leaves whole stages undetected.
2. Because ignoring the server blinds you to a real hostile dump there; a narrow exclusion (postgres, from cron) keeps the detection while silencing the authorised backup — precision, not a blind spot.
3. Because the attacker's backup download fired no alert at all, so that gap needs a detection to catch the same theft sooner next time.
4. A stated, testable hypothesis driving the search (e.g. "the stolen key was reused on other servers") with queries that prove or disprove it — not undirected browsing.
5. First — the stages with no alert (often cloud download and persistence) are the gaps the attack exploited, so they add the most value and should be covered before the already-alerting stages.

## Your variation

List the stages of your attack, mark which fired an alert and which did not, and name the one new detection that would have caught the attack *earliest*. Justify why that stage is the highest-value place to add a rule.

## Workplace note

Turning an incident into tested detections and a disciplined hunt is what makes a SOC better after every incident, and panels (and interviewers) always ask "what would have caught this sooner?" The analyst who answers with precise, tested rules for the quiet stages — and a hypothesis-driven hunt that found the persistence the alerts missed — is demonstrating exactly the judgement a world-class detection team is built on.
