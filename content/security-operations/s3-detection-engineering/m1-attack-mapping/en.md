---
id: m1-attack-mapping
lang: en
title: "Mapping behaviour to MITRE ATT&CK"
minutes: 150
outcomes:
  - "Navigate MITRE ATT&CK: tactics, techniques, sub-techniques, data sources, detections."
  - "Map observed attacker behaviour from S1 and S2 to techniques with evidence."
  - "Prioritise techniques for detection by threat relevance and visibility."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** What should we detect first?

We have found a lot in S1 and S2, and we have alerts for almost none of it. Before writing rules, map what attackers have actually done at KFL to MITRE ATT&CK, check what our logs can see, and pick the techniques we should detect first.

## Concept

**MITRE ATT&CK** (attack.mitre.org) is a public knowledge base of real attacker behaviour:

- **Tactics** are goals (the columns): Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact.
- **Techniques** and **sub-techniques** are ways to reach them, with IDs: T1110 Brute Force, T1110.003 Password Spraying; T1059.001 PowerShell; T1547.001 Registry Run Keys / Startup Folder; T1136 Create Account; T1098 Account Manipulation; T1070.001 Clear Windows Event Logs; T1071.001 Web Protocols (C2); T1071.004 DNS (C2); T1048 Exfiltration Over Alternative Protocol; T1505.003 Web Shell; T1078 Valid Accounts.
- Each technique page lists **procedure examples**, **data sources and components** to detect it, and **mitigations**.

**ATT&CK Navigator** (a free web tool) colours techniques to show coverage, threat relevance or priorities, and exports layers as JSON.

**Mapping well**: map **behaviour**, not tools ("ran encoded PowerShell from Excel" → T1204.002 Malicious File, T1059.001 PowerShell, T1027 Obfuscated Files or Information). Cite the evidence for each mapping. One action can map to several techniques.

**Prioritising**: high where (a) the technique has been seen at KFL or is common for relevant threat groups, (b) we have the data to detect it (S1 log-source map), and (c) the impact is high. Low visibility techniques become **data collection** recommendations instead.

**Visual:** the linked view "KFL in ATT&CK" shows the Navigator matrix with techniques seen in S1/S2 in red, detectable-with-current-logs in green outline, and clicking a cell shows the KFL evidence.

## Watch it done

Wanjiru maps the Lagos incident from S1 M1: T1110.003 (4625 spray), T1078 (4624 for t.adeyemi), T1136.001 Local Account (4720), T1098 (4732 to Administrators), T1070.001 (1102). All five have good Windows Security visibility. Then the Accra laptop (S1 M2): T1566.001 → T1204.002 → T1059.001 → T1027 → T1105 Ingress Tool Transfer → T1547.001 → T1071.001. Visibility: good on finance laptops (Sysmon), poor elsewhere. She records both in a Navigator layer.

## Lab

1. Map every attacker action from S1 Missions 1–5 and S2 Missions 1–5 to ATT&CK techniques (ID and name), with the evidence reference for each, in `SOC/S3/m1/mapping.csv`.
2. Build a Navigator layer (`kfl-observed.json`) marking observed techniques, and a second layer from your S1 coverage matrix.
3. Choose and justify the 10 techniques to detect first (relevance, visibility, impact) in `priorities.md`.
4. Run `lil-check soc-s3-m1` (validates technique IDs and that every mapping has evidence).

## Your variation

A colleague mapped "used PowerShell" to T1059 for every event that mentions powershell.exe, including IT's signed admin scripts. What is wrong with mapping this way?

## Check

Answer the questions in this Mission's check.

## Workplace note

ATT&CK is the shared language of SOCs, threat intelligence and security vendors. Interviewers often ask candidates to map a scenario to techniques. Coverage maps built on ATT&CK drive detection roadmaps and budget requests.
