---
id: m2-writing-sigma-rules
lang: en
title: "Writing Sigma rules"
minutes: 180
outcomes:
  - "Write valid Sigma rules: logsource, detection selections, conditions, metadata and ATT&CK tags."
  - "Use field modifiers (contains, startswith, endswith, all, re, base64offset) correctly."
  - "Convert rules to a query language with sigma-cli and understand backend limits."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Rules that survive a SIEM change

KFL may move SIEMs next year. If our detections are written in one vendor's query language, we rewrite everything. Sigma is a vendor-neutral format: write once, convert to any SIEM. Write your first rules for the top techniques you chose.

## Concept

**Sigma** is an open, YAML-based format for detection rules, maintained by SigmaHQ. A rule describes **what to look for in which logs**; **backends** (in `sigma-cli` / pySigma) convert it to Splunk SPL, Elastic queries, Microsoft Sentinel KQL and others.

```yaml
title: Office Application Spawning a Script Interpreter
id: 7b1f6c2e-0d4a-4e8b-9a51-2f3c8d9e1a10
status: experimental
description: Detects Word, Excel or PowerPoint starting cmd, PowerShell or script hosts, typical of malicious documents.
references:
  - https://attack.mitre.org/techniques/T1204/002/
author: KFL SOC
date: 2027-07-01
tags:
  - attack.execution
  - attack.t1204.002
  - attack.t1059.001
logsource:
  product: windows
  category: process_creation
detection:
  selection_parent:
    ParentImage|endswith:
      - '\WINWORD.EXE'
      - '\EXCEL.EXE'
      - '\POWERPNT.EXE'
  selection_child:
    Image|endswith:
      - '\cmd.exe'
      - '\powershell.exe'
      - '\wscript.exe'
      - '\mshta.exe'
  condition: selection_parent and selection_child
falsepositives:
  - Rare legitimate macros that call scripts; document and filter by path or signer
level: high
```

**Key parts**

- **logsource**: `product`, `category` (process_creation, network_connection, dns_query, file_event...) or `service` (security, sysmon, sshd, cloudtrail).
- **detection**: named **selections** (maps of field: value), lists mean OR, multiple fields in one map mean AND. **Modifiers**: `|contains`, `|startswith`, `|endswith`, `|all` (all list values), `|re` (regular expression), `|base64offset|contains` (find base64-encoded strings), `|cidr`. **condition**: combine selections with `and`, `or`, `not`, `1 of selection_*`, `all of them`.
- **Metadata**: unique `id` (UUID), `status`, `level`, ATT&CK `tags`, `falsepositives`, `references`.
- **Aggregations** (counts over time, like "20 failed logons in 5 minutes") are handled by **Sigma correlation rules** or by your SIEM; check what your backend supports.

**Tools**: `pip install sigma-cli` (pin the version), `sigma check rules/` (validates), `sigma plugin install splunk`, `sigma convert -t splunk -p sysmon rule.yml`. The LIL kit adds `lil-check sigma-test` to run rules directly against our JSONL datasets (Mission 3).

**Licences**: SigmaHQ's public rules are released under the Detection Rule License (DRL); reuse them with attribution as the licence requires.

**Visual:** the linked view "A Sigma rule and the events it matches" shows a rule on the left and a list of events on the right; edit a selection or modifier and watch matches appear and disappear.

## Watch it done

Wanjiru writes three rules from her priorities: the Office-spawns-interpreter rule above; "Security event log cleared" (`service: security`, `EventID: 1102`); and "New local admin" (`EventID: 4732` with `TargetUserName: Administrators`). She runs `sigma check`, converts each to Splunk and to the kit's DuckDB-SQL target to see what the backend produces, and notes that the third rule is noisy during onboarding (Mission 4).

## Lab

1. Install the pinned sigma-cli version from the SOC kit.
2. Write at least five rules in `SOC/S3/rules/` for techniques from your Mission 1 priorities, covering at least three log sources (Windows Security, Sysmon, Linux auth, web, CloudTrail).
3. Each rule must pass `sigma check`, have a fresh UUID, ATT&CK tags, `falsepositives` and `level`.
4. Convert each to one SIEM language of your choice and save the output beside it.
5. Run `lil-check soc-s3-m2`. It validates structure and metadata and runs each rule against a small sample.

## Your variation

Rewrite the Office rule so it also catches renamed copies of PowerShell. Which field would you use instead of `Image`, and why?

## Check

Answer the questions in this Mission's check.

## Workplace note

Detection engineering is one of the fastest-growing SOC specialisms. Sigma is widely used for sharing and portability; most SIEMs and many EDR platforms can import it. Rules are code: they need IDs, versions, reviews and tests.
