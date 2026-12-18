---
id: m1-windows-security-events
lang: en
title: "Windows Security events"
minutes: 180
outcomes:
  - "Read Windows Security log events: logons, failures, privilege use, account and group changes, log clearing."
  - "Interpret logon types and the fields that matter (account, source, workstation, process)."
  - "Reconstruct a short account-misuse story from Security events."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau, SOC lead (Nairobi)
**Subject:** Welcome to the SOC: the Lagos domain controller

Welcome. Your first shift starts with the Lagos office domain controller. Overnight it recorded a burst of failed logons followed by a success and a new account. Before you touch any tool, you must be able to read Windows Security events like sentences. Tell me what happened, in order, with event IDs as evidence.

## Concept

Windows writes security-relevant actions to the **Security** event log when auditing is enabled (by Group Policy in a domain). Each event has an **Event ID**, a time, the computer, and fields.

**The events you will read every day**

| ID | Meaning | Key fields |
|---|---|---|
| 4624 | Successful logon | TargetUserName, LogonType, IpAddress, WorkstationName, LogonProcessName |
| 4625 | Failed logon | TargetUserName, LogonType, IpAddress, Status/SubStatus (why it failed) |
| 4634 / 4647 | Logoff | TargetUserName |
| 4648 | Logon with explicit credentials (runas, scripts) | SubjectUserName, TargetUserName, TargetServerName |
| 4672 | Special privileges assigned to a new logon (admin-equivalent) | SubjectUserName, PrivilegeList |
| 4688 | Process created (with command line if that audit setting is on) | NewProcessName, CommandLine, ParentProcessName |
| 4720 | User account created | TargetUserName, SubjectUserName (who created it) |
| 4728 / 4732 / 4756 | Member added to a security-enabled global / local / universal group | MemberName, TargetUserName (the group) |
| 4740 | Account locked out | TargetUserName, caller computer |
| 4768 / 4769 / 4771 | Kerberos ticket requested / service ticket / pre-authentication failed | TargetUserName, IpAddress, ServiceName |
| 4776 | NTLM credential validation | TargetUserName, Workstation, Status |
| 1102 | The audit log was cleared | SubjectUserName |

**Logon types** tell you *how* someone logged on: **2** interactive (at the keyboard), **3** network (file share, many services), **4** batch (scheduled task), **5** service, **7** unlock, **10** RemoteInteractive (RDP), **11** cached credentials.

**Failure reasons** in 4625 SubStatus: `0xC000006A` wrong password, `0xC0000064` user does not exist, `0xC0000234` account locked, `0xC0000072` account disabled. Many `0xC0000064` across different names suggests someone guessing usernames; many `0xC000006A` for one name is password guessing; one failure across many accounts from one IP is **password spraying**.

**Think in stories:** who (account), from where (IP, workstation), how (logon type, process), what next (privileges, new accounts, group changes, log clearing).

**Visual:** the step-through "One login, five log sources" follows Ama Owusu logging on to her laptop in Accra and opening the file share: you see the 4768/4769 on the domain controller, 4624 type 2 on the laptop, 4624 type 3 on the file server, the Sysmon process events, and the VPN log, side by side.

## Watch it done

Wanjiru filters the Lagos DC events (exported to JSON) for 01:00–02:00 and reads aloud:

1. 01:12–01:19: 1,340 × 4625 type 3 from `198.51.100.23`, 1,200 different TargetUserNames, SubStatus mostly `0xC0000064`: username guessing.
2. 01:21–01:24: 214 × 4625 for real KFL users, one each, `0xC000006A`: password spraying.
3. 01:24:51: 4624 type 3 for `t.adeyemi` from the same IP. A spray succeeded.
4. 01:27: 4648 then 4720 `svc-backup2` created by `t.adeyemi`; 4732 `svc-backup2` added to Administrators.
5. 01:33: 1102 audit log cleared by `svc-backup2` on a file server.

Her note: "Spray success on t.adeyemi, persistence via new local admin, anti-forensics. Escalate P1."

## Lab

Your SOC Analyst Kit provides `SOC/S1/m1/lagos-dc.jsonl` (about 25,000 events, one JSON object per line, from the KFL Lagos domain controller and two servers) and a viewer command `lil-check soc-view` that prints events as readable lines.

1. Count events by Event ID and list the ten most common. Which are normal background, which deserve attention? Use DuckDB (Mission 6 goes deeper) or Python, and record the query.
2. Find the password-spraying window: start, end, source IP, number of accounts tried, SubStatus mix.
3. Find the first successful logon from the attacking IP and everything that account did in the next 30 minutes (4648, 4672, 4688, 4720, 4732, 1102).
4. Write a 10-line timeline in `SOC/S1/m1/timeline.md`: time (UTC), host, event ID, what it means.
5. Run `lil-check soc-s1-m1`.

## Your variation

Wanjiru asks: "If auditing for 4688 command lines was off on the file server, what would we not know, and where else could we look?" Answer in three sentences.

## Check

Answer the questions in this Mission's check.

## Workplace note

Every SOC reads Windows Security events daily, usually inside a SIEM rather than Event Viewer. Knowing what is *not* logged by default (process command lines, PowerShell script blocks, some object access) is as important as knowing the IDs: it decides what you can and cannot prove.
