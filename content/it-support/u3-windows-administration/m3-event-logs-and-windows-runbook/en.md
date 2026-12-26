---
id: m3-event-logs-and-windows-runbook
lang: en
title: "Event logs and the Windows runbook (module proof)"
minutes: 240
outcomes:
  - "Read Windows event logs to answer support questions."
  - "Recognise key event IDs."
  - "Write a runbook for common Windows tasks."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** What happened on ACC-03?

Abena was locked out yesterday and the reception printer keeps dying. I exported the event log from ACC-03. Answer the questions in `event-questions.md`, then write our Windows runbook: this is your module proof.

## Concept

**Event Viewer** (eventvwr.msc) records what Windows and applications do. Main logs: **System** (drivers, services, disks), **Application** (programs), **Security** (logons, account changes; needs auditing enabled).

**Event IDs every support person should know**
- 4624 successful logon; **4625 failed logon** (wrong password); **4740 account locked out**.
- 7034 / 7031 a service terminated unexpectedly (for example the Print Spooler).
- 41 Kernel-Power: the PC restarted without a clean shutdown (power cut, overheating).
- 2013 low disk space; 1014 DNS name resolution timed out.

**Filtering**: Event Viewer > Filter Current Log by ID; PowerShell: `Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625} | Group-Object {$_.Properties[5].Value}` counts failed logons per account. Exported CSV can be filtered in Calc.

**A runbook** is a short, tested set of procedures for routine tasks, so anyone on the desk can do them the same way. KFL's Windows runbook sections: New PC build, Users and groups, Updates, Software, Event logs, Remote support (with the user's consent, using the approved tool).

**Interactive:** From lockout to cause. Efua is locked out for the third time this week. The log knows why.

## Watch it done

Ama filters event 4625 and groups by account: one account has far more failures than the others, and a 4740 lockout follows the fifth. She calls the user: her phone still had the old password saved in its email app, retrying all morning.

## Lab: module proof

1. Read `ITS/M3/security-events.csv` and `event-questions.md`.
2. Write `ITS/M3/event-answers.csv` (`question,answer`) for q1 to q5.
3. Write `ITS/M3/windows-runbook.md` (300+ words) with sections: New PC build, Users and groups, Updates, Software, Event logs, Remote support.
4. Run `lil-check its-m3-m3`, then submit for tutor review.

## Your variation

On a Windows PC, open Event Viewer and find the last 4624 logon for your account. What logon type was it?

## Check

Answer the questions in this Mission's check.

## Workplace note

Runbooks turn individual know-how into team capability, and event log skills are the first step toward system administration and security work.
