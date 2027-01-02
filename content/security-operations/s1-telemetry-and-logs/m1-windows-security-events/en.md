---
id: m1-windows-security-events
lang: en
title: "Windows Security events"
minutes: 180
outcomes:
  - "Read Windows Security log events: logons, failures, privilege use, account and group changes, log clearing."
  - "Interpret logon types and the fields that matter (account, source, workstation, process)."
  - "Tell username guessing, password spraying and password guessing apart from the failure codes."
  - "Reconstruct a short account-misuse story from Security events, with event IDs as evidence."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau, SOC lead (Nairobi)
**Subject:** Welcome to the SOC — the Lagos domain controller

Welcome to your first shift. It starts where most SOC work starts: reading logs. Overnight the Lagos office domain controller recorded a burst of failed logons, then a success, then a new account. Before you touch a single tool, you must read Windows Security events the way you read sentences — who, from where, how, and what they did next.

Tell me what happened, in order, with event IDs as the evidence. If you can do that, you can do this job.

## Before you begin

No tool to install for the reading itself — the lab gives you the events as JSON and a viewer. You need the SOC Analyst Kit's S1 datasets and, later, DuckDB (from the setup mission) for counting.

```console
$ lil-check setup-check security-operations
duckdb 1.1.x ... ok   |  python 3.12 ... ok
$ lil-check soc-view SOC/S1/m1/lagos-dc.jsonl --head 1
2027-05-11T01:12:03Z lagos-dc EventID=4625 TargetUserName=aadmin LogonType=3 IpAddress=198.51.100.23
```

The one idea to hold: **a Windows Security event is a sentence, and the Event ID is its verb.** 4625 is "failed to log on", 4624 is "logged on", 4720 is "created an account", 1102 is "cleared the log". Learn the dozen verbs and their key fields and you can read an attacker's whole night out of the log, in order, before you open any clever tool. The tools come later; the reading is the skill that never goes out of date, because the attacker's actions — guess, get in, make themselves admin, hide the traces — always leave these same sentences behind.

## Concept

Windows writes security-relevant actions to the **Security** event log when auditing is on (set by Group Policy in a domain). Every event carries an **Event ID**, a timestamp, the computer, and a set of fields.

### The verbs you will read every day

| ID | Meaning | Key fields |
|---|---|---|
| 4624 | Successful logon | TargetUserName, LogonType, IpAddress, WorkstationName, LogonProcessName |
| 4625 | Failed logon | TargetUserName, LogonType, IpAddress, Status/SubStatus (why) |
| 4634 / 4647 | Logoff | TargetUserName |
| 4648 | Logon with explicit credentials (runas, scripts) | SubjectUserName, TargetUserName, TargetServerName |
| 4672 | Special privileges assigned at logon (admin-equivalent) | SubjectUserName, PrivilegeList |
| 4688 | Process created (with command line if that audit is on) | NewProcessName, CommandLine, ParentProcessName |
| 4720 | User account created | TargetUserName, SubjectUserName (who created it) |
| 4728 / 4732 / 4756 | Member added to a global / local / universal security group | MemberName, TargetUserName (the group) |
| 4740 | Account locked out | TargetUserName, caller computer |
| 4768 / 4769 / 4771 | Kerberos ticket granted / service ticket / pre-auth failed | TargetUserName, IpAddress, ServiceName |
| 4776 | NTLM credential validation | TargetUserName, Workstation, Status |
| 1102 | The audit log was cleared | SubjectUserName |

### Logon types tell you *how*

The `LogonType` field on 4624/4625 is as important as the verb:

| Type | Meaning | Where you see it |
|---|---|---|
| 2 | Interactive (keyboard) | someone at the machine |
| 3 | Network | file shares, many services, remote auth |
| 4 | Batch | scheduled tasks |
| 5 | Service | a service starting |
| 7 | Unlock | returning to a locked screen |
| 10 | RemoteInteractive | RDP |
| 11 | Cached | logged on with cached domain credentials (offline) |

A type 10 (RDP) success from an unfamiliar IP at 02:00 is a different story from a type 2 at a desk at 09:00, even though both are "4624".

### Failure reasons name the attack

The `SubStatus` on a 4625 says *why* it failed, and the pattern across many events names the technique:

| SubStatus | Means | Pattern that matters |
|---|---|---|
| 0xC0000064 | user does not exist | many different names from one IP = **username guessing** |
| 0xC000006A | wrong password | many for *one* name = **password guessing**; one each across many names = **password spraying** |
| 0xC0000234 | account locked out | repeated attempts hit the lockout policy |
| 0xC0000072 | account disabled | someone trying dormant accounts |
| 0xC0000193 | account expired | often an old service account |

Spraying is the dangerous one, because it stays *under* the lockout threshold: one or two guesses per account, across hundreds of accounts, until one weak password gives way.

### What one event looks like

A single 4625, as the kit stores it (one JSON object per line), carries everything the table above names:

```json
{"TimeCreated":"2027-05-11T01:21:14Z","EventID":4625,"Computer":"lagos-dc",
 "TargetUserName":"t.adeyemi","LogonType":3,"IpAddress":"198.51.100.23",
 "SubStatus":"0xC000006A","WorkstationName":"-","LogonProcessName":"NtLmSsp"}
```

Read it as a sentence: at 01:21, `t.adeyemi` failed a network logon (type 3) from `198.51.100.23` with the wrong password (`0xC000006A`). The viewer flattens the same event to one line so you can scan hundreds quickly:

```console
$ lil-check soc-view SOC/S1/m1/lagos-dc.jsonl --where EventID=4625 --head 3
01:21:14 lagos-dc 4625 t.adeyemi type=3 ip=198.51.100.23 sub=0xC000006A (bad password)
01:21:15 lagos-dc 4625 r.okeke  type=3 ip=198.51.100.23 sub=0xC000006A (bad password)
01:21:16 lagos-dc 4625 a.bello  type=3 ip=198.51.100.23 sub=0xC000006A (bad password)
```

One wrong password per account, one IP, one a second: the shape of a spray, visible before you count anything.

### Read in stories, not lines

For any suspicious cluster, answer four questions in order: **who** (the account), **from where** (IP, workstation), **how** (logon type, process), and **what next** (privileges gained, accounts created, groups changed, logs cleared). The "what next" is where a failed attack becomes a breach.

**Interactive:** One login, five log sources. Ama signs in at 08:01 and two computers write it down in five events. Then read the same five events at 01:12, when it is not Ama.

## Watch it done

Wanjiru exports the Lagos DC events for 01:00–02:00 to JSON and reads them aloud as a story:

1. **01:12–01:19** — 1,340 × 4625, type 3, from `198.51.100.23`, across 1,200 different `TargetUserName`s, SubStatus mostly `0xC0000064`: *username guessing*.
2. **01:21–01:24** — 214 × 4625 for real KFL users, one each, `0xC000006A`: *password spraying*.
3. **01:24:51** — a single **4624**, type 3, `t.adeyemi`, from the same IP: *a spray guess worked*.
4. **01:27** — **4648** then **4720** creating `svc-backup2`, by `t.adeyemi`; **4732** adds `svc-backup2` to Administrators: *persistence as a local admin*.
5. **01:33** — **1102**, the audit log cleared, by `svc-backup2`, on a file server: *anti-forensics*.

The counting that backs step 1 of her story takes one query, and its output is the whole spray laid bare minute by minute:

```text
minute               IpAddress        fails  accounts
2027-05-11 01:12:00  198.51.100.23      240       240   <- username guessing (distinct names)
2027-05-11 01:13:00  198.51.100.23      200       200
2027-05-11 01:21:00  198.51.100.23      180       180   <- spraying real users
```

`fails ≈ accounts` in every minute is the signature: one attempt per account, never enough on any single name to trip the lockout. A normal busy morning would show many failures concentrated on a *few* fat-fingered accounts, not one-each across hundreds.

Her escalation note is three lines: "Spray success on `t.adeyemi` 01:24:51 from 198.51.100.23; persistence via new local admin `svc-backup2`; audit log cleared on FS-LAG-02. P1 — account compromise with hands-on-keyboard activity."

## Lab

The SOC Analyst Kit provides `SOC/S1/m1/lagos-dc.jsonl` — about 25,000 events, one JSON object per line, from the Lagos domain controller and two servers — and a viewer, `lil-check soc-view`, that prints events as readable lines.

1. **Count by Event ID** and list the ten most common. Decide which are normal background and which deserve attention. Use DuckDB (Mission 6 goes deeper) or Python, and record the query:

```sql
SELECT EventID, count(*) AS n
FROM read_json_auto('SOC/S1/m1/lagos-dc.jsonl')
GROUP BY EventID ORDER BY n DESC LIMIT 10;
```

2. **Find the spraying window**: its start and end, the source IP, how many accounts were tried, and the SubStatus mix. A query like this isolates it:

```sql
SELECT date_trunc('minute', TimeCreated::TIMESTAMP) AS minute, IpAddress,
       count(*) AS fails, count(DISTINCT TargetUserName) AS accounts
FROM read_json_auto('SOC/S1/m1/lagos-dc.jsonl')
WHERE EventID = 4625
GROUP BY ALL HAVING accounts > 20
ORDER BY minute;
```

3. **Find the first success from the attacking IP** and everything that account did in the next 30 minutes (4648, 4672, 4688, 4720, 4732, 1102):

```sql
SELECT TimeCreated, EventID, TargetUserName, SubjectUserName, IpAddress
FROM read_json_auto('SOC/S1/m1/lagos-dc.jsonl')
WHERE IpAddress = '198.51.100.23' AND EventID = 4624
ORDER BY TimeCreated LIMIT 1;
```

Then widen to the 30 minutes after that timestamp, keeping only the "what next" verbs, and the persistence chain falls out in order:

```sql
SELECT TimeCreated, EventID, COALESCE(TargetUserName, MemberName) AS target, SubjectUserName
FROM read_json_auto('SOC/S1/m1/lagos-dc.jsonl')
WHERE TimeCreated::TIMESTAMP
      BETWEEN TIMESTAMP '2027-05-11 01:24:51'
          AND TIMESTAMP '2027-05-11 01:24:51' + INTERVAL 30 MINUTE
  AND EventID IN (4648, 4672, 4688, 4720, 4732, 1102)
ORDER BY TimeCreated;
-- 4648 -> 4720 (svc-backup2 created) -> 4732 (added to Administrators) -> 1102 (log cleared)
```

4. **Write a 10-line timeline** in `SOC/S1/m1/timeline.md`: time (UTC), host, Event ID, and what it means in plain words — one line per step of the story.
5. Run `lil-check soc-s1-m1`. It checks your spray window, the compromised account, and the persistence and log-clearing events.

**Try it yourself:** before you run step 2, predict what the query would wrongly flag if you dropped the `HAVING accounts > 20` line — which ordinary, non-attack minutes would then appear, and why a busy morning of normal logins could look like spraying without that filter.

## Common mistakes

- Reading 4625s one at a time. The attack is in the *pattern* — the count, the spread across accounts, the SubStatus mix — not any single failure.
- Treating every 4624 as benign. A success is the most important event in a spray; it is the moment the attacker got in.
- Ignoring the logon type. A type 3 or type 10 success from an external IP is a very different story from a type 2 at a desk.
- Forgetting that 1102 (log cleared) is itself evidence — the gap it leaves is a finding, not a dead end.
- Trusting local event times without checking the clock and zone; correlate in UTC.

## Go deeper

A few IDs reward deeper knowledge. **4768/4769** (Kerberos) reveal attacks that never touch a password prompt: a flood of 4769 service-ticket requests for many services from one account is *Kerberoasting* (harvesting tickets to crack offline). One query surfaces it — an account asking for an improbable number of distinct services:

```sql
SELECT TargetUserName, count(DISTINCT ServiceName) AS services
FROM read_json_auto('SOC/S1/m1/lagos-dc.jsonl')
WHERE EventID = 4769
GROUP BY TargetUserName HAVING services >= 40
ORDER BY services DESC;
```

A normal user touches a handful of services a day; forty-plus distinct service tickets from one account in minutes is harvesting, not work. **4672** on a normal user's logon is worth a glance — why did a standard account get admin-equivalent privileges? And **4688 with command line auditing** is the single most valuable Windows audit setting for a SOC, because it turns "a process ran" into "*this command* ran"; its absence (see the Your variation) is a blind spot you should know you have.

Beyond the Security log, **PowerShell** writes to its own logs: script block logging (event 4104 in `Microsoft-Windows-PowerShell/Operational`) records the actual code run, even when it was passed as encoded base64 — which you will meet in the next mission with Sysmon.

**Think it through:** you see 214 failures (one per account) with no success, then silence for an hour, then a single 4624 for one of those accounts from a *different* IP. Is the spray over, or did it work? *(Assume it may have worked: the attacker often guesses from one set of IPs and logs in from another. Investigate that 4624 — its logon type, what the account did next — before deciding the spray failed.)*

## Check yourself

1. Event 4625 with SubStatus `0xC0000064` appears for 900 different usernames from one IP in two minutes. What is it, and is it succeeding?
2. What does LogonType 10 mean, and why does it change how you read a 4624?
3. You find a 4720 followed by a 4732. Tell the two-event story in one sentence.
4. Why is a 1102 event both a problem and a clue?
5. One account shows 200 × 4625 with `0xC000006A` and no success. A different account shows one 4625 then one 4624 from the same IP. Which is the more urgent, and why?

**Answers.**
1. Username guessing (the target accounts do not exist). On its own it is not succeeding — but it is reconnaissance that usually precedes spraying against the names that *do* exist, so it is an early warning.
2. RemoteInteractive — an RDP session. A 4624 type 10 from an unfamiliar external IP is remote hands-on access, far more serious than a type 3 network authentication or a type 2 at the keyboard.
3. An account was created (4720) and immediately added to a privileged group (4732) — the classic persistence move of giving a new account admin rights.
4. The audit log was cleared — a problem because you have lost evidence (often deliberate anti-forensics), and a clue because clearing the log is itself a high-signal action that tells you an attacker was covering tracks, and when.
5. The second. Many failures with no success is a contained brute-force attempt; a failure immediately followed by a success from the same IP is a *compromise in progress* — someone just got in.

## Your variation

Wanjiru asks: "If command-line auditing for 4688 was off on the file server, what would we not know about what the attacker ran there, and where else could we look?" Answer in three sentences, naming at least one alternative source (Sysmon, PowerShell script-block logs, or the file server's own application logs).

## Workplace note

Every SOC reads Windows Security events daily — usually inside a SIEM, not Event Viewer. Knowing what is *not* logged by default (process command lines, PowerShell script blocks, many object-access events) is as valuable as knowing the IDs, because it decides what you can and cannot prove in an incident report. "We cannot confirm what ran, because command-line auditing was off" is an honest, professional sentence; guessing is not.
