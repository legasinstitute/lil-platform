---
id: m7-log-source-map
lang: en
title: "Building a log-source map (Module S1 proof)"
minutes: 240
outcomes:
  - "Inventory KFL's log sources: what each records, where it lives, retention, format and owner."
  - "Map log sources to the questions and ATT&CK techniques they can answer, and find gaps."
  - "Write a log source guide other analysts can use on shift."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S1 proof: the KFL log source guide

New analysts waste their first weeks finding out where logs are and what they contain. Write the guide you wish you had had: every KFL log source, what it can prove, how to get to it, and what we cannot see. This is your Module S1 proof.

## Concept

A **log-source map** (or data source inventory) answers, for each source:

| Field | Example |
|---|---|
| Source | Windows Security, Lagos domain controllers |
| Records | logons (4624/4625), Kerberos, account and group changes |
| Not recorded | process command lines (4688 CL audit off), PowerShell script blocks |
| Format and access | EVTX, forwarded to the log store as JSON; DuckDB path; SIEM index |
| Retention | 90 days hot, 1 year archive |
| Volume | about 2 million events per day |
| Owner and contact | IT Lagos (Tunde Adeyemi) |
| Time zone and clock | UTC, NTP from DC |
| Key fields | TargetUserName, IpAddress, LogonType |
| Answers questions like | "Who logged on where, how, from where?" |
| ATT&CK coverage | T1078 Valid Accounts, T1110 Brute Force, T1136 Create Account, T1098 Account Manipulation, T1070.001 Clear Windows Event Logs |

**Coverage and gaps**: map sources to **ATT&CK data sources and components** (for example "Logon Session: Logon Session Creation", "Process: Process Creation", "Network Traffic: Network Connection Creation"). A matrix of techniques vs sources shows where you are blind. **Gaps** become recommendations with cost and priority.

**Make it usable**: a one-page overview diagram, then one section per source with example queries (DuckDB and SIEM) and "gotchas" (time zone quirks, proxy IPs, user name formats). Keep it in Git; review quarterly.

**Visual:** the 3D model "KFL across four offices" shows every log source as a beacon on the network map, sized by volume and coloured by retention; click one to open its section in the guide.

## Watch it done

Wanjiru shows the first two sections of the guide she wrote when the Nairobi SOC opened: the overview diagram, the Windows DC section with three DuckDB queries, and the "Gaps" table that led to Sysmon being deployed on finance laptops.

## Lab: Module S1 proof

Use `SOC/S1/m7/kfl-environment.md` (the kit's description of KFL's systems in four offices and AWS) and everything you learned in Missions 1–6.

1. Write `kfl-log-source-guide.md` in a Git repository: overview diagram (Mermaid or an image), and a section for at least eight log sources using the fields above.
2. For each source, include two example queries that worked on the S1 datasets.
3. Build `coverage.csv`: at least 20 ATT&CK techniques (ID and name) by your sources, marking full, partial or none.
4. Write a "Gaps and recommendations" section: the five most important gaps, why, and a prioritised recommendation for each.
5. Run `lil-check soc-s1-proof`, then submit the repository for tutor review against the S1 rubric.

## Your variation

Wanjiru can afford only one new log source this year. Make the case for one, in five sentences, using your coverage matrix.

## Check

Answer the questions in this Mission's check.

## Workplace note

Mature SOCs maintain exactly this kind of data source inventory and ATT&CK coverage map; it drives budget decisions and detection engineering (Module S3). Being able to say precisely what you can and cannot see is the foundation of honest incident reporting.
