---
id: m1-attack-mapping
lang: en
title: "Mapping behaviour to MITRE ATT&CK"
minutes: 150
outcomes:
  - "Navigate MITRE ATT&CK: tactics, techniques, sub-techniques, data sources, detections."
  - "Map observed attacker behaviour from S1 and S2 to techniques with evidence."
  - "Prioritise techniques for detection by threat relevance and visibility."
  - "Avoid the tool-name trap: map what was done, not which binary ran."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** What should we detect first?

We found a great deal in S1 and S2, and we have alerts for almost none of it. Before anyone writes a single rule, map what attackers have *actually done* at KFL to MITRE ATT&CK, check what our logs can see, and give me a justified top-ten list of techniques to detect first. I will not approve detection work that is not grounded in real behaviour and real visibility.

## Before you begin

This mission uses the attacker actions you already documented in S1 (the Lagos spray-and-persist, the Accra phishing-to-C2 chain) and S2 (the beacon, the DNS tunnel). You will also need the S1 log-source map. No new dataset — the raw material is your own earlier work plus the public ATT&CK knowledge base at attack.mitre.org.

```console
$ head -3 SOC/S3/m1/README.md
# Map S1+S2 behaviour to ATT&CK, check visibility, prioritise.
# Output: mapping.csv, kfl-observed.json (Navigator), priorities.md
```

The one idea to hold: **ATT&CK turns "stuff happened" into a shared, prioritisable language — but only if you map behaviour, not tools.** "powershell.exe ran" is not a technique; "ran an encoded PowerShell command launched by Excel" maps to three (malicious file, PowerShell, obfuscation). Get that right and you can lay the whole KFL incident on the same matrix the threat-intelligence world uses, see exactly which attacker behaviours you can and cannot detect today, and pick the first ten rules to write on evidence rather than gut feel. Map by tool name instead and you will flag every admin's legitimate PowerShell and claim coverage you do not have.

## Concept

**MITRE ATT&CK** (attack.mitre.org) is a public, continually updated knowledge base of real-world attacker behaviour.

- **Tactics** are the attacker's goals — the columns of the matrix: Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact.
- **Techniques** and **sub-techniques** are the ways to reach a goal, each with an ID:

| ID | Technique |
|---|---|
| T1110 / T1110.003 | Brute Force / Password Spraying |
| T1059.001 | PowerShell |
| T1547.001 | Registry Run Keys / Startup Folder |
| T1136 / T1136.001 | Create Account / Local Account |
| T1098 | Account Manipulation |
| T1070.001 | Clear Windows Event Logs |
| T1071.001 / T1071.004 | C2 over Web Protocols / DNS |
| T1048 | Exfiltration Over Alternative Protocol |
| T1505.003 | Web Shell |
| T1078 | Valid Accounts |

- Each technique page lists **procedure examples**, the **data sources and components** that detect it, and **mitigations** — which is how you connect a technique to whether *you* can see it.

**ATT&CK Navigator** is a free web tool that colours techniques to show coverage, threat relevance or priority, and exports a layer as JSON you can version and share.

### Mapping well

Map **behaviour**, not tools. "Ran an encoded PowerShell command from an Excel macro" maps to **T1204.002** (Malicious File), **T1059.001** (PowerShell) and **T1027** (Obfuscated Files or Information) — three techniques, one action. Cite the evidence (the event ID, the log line, the uid) for every mapping, and accept that one action often maps to several techniques.

### Prioritising

Rate a technique **high** where (a) it has been seen at KFL or is common for threat groups relevant to the sector, (b) you have the data to detect it (your S1 log-source map), and (c) its impact is high. Scoring each axis 1–3 and multiplying makes the roadmap fall out in order:

```text
technique     relevance  visibility  impact  score  -> action
T1110.003           3         3         2      18   detect now (seen, visible, real)
T1070.001           2         3         3      18   detect now (log clearing, high signal)
T1059.001           3         1         3       9   detect where Sysmon exists; collect elsewhere
T1055 (injection)   2         1         3       6   data-collection recommendation (no visibility)
```

Techniques you cannot currently see become **data-collection recommendations**, not detection rules — you cannot write a rule for a log you do not have.

**Interactive:** KFL in ATT&CK. Drop every step of the Lagos incident into the matrix, then watch the blind columns light up where KFL has no visibility.

## Watch it done

Wanjiru maps the Lagos incident from S1 m1, citing the evidence for each:

| Behaviour | Technique | Evidence |
|---|---|---|
| 4625 spray across accounts | T1110.003 | m1 spray-window query |
| 4624 success for t.adeyemi from the spray IP | T1078 | m1 first-success query |
| 4720 new local account | T1136.001 | Security event 4720 |
| 4732 added to Administrators | T1098 | Security event 4732 |
| 1102 log cleared | T1070.001 | Security event 1102 |

All five have good Windows Security visibility. Then the Accra phishing chain (S1 m2): T1566.001 → T1204.002 → T1059.001 → T1027 → T1105 (Ingress Tool Transfer) → T1547.001 → T1071.001. Visibility here is good on the finance laptops (Sysmon) but poor elsewhere — so some of these become collection recommendations, not rules. She records both chains as a Navigator layer.

## Lab

1. Map **every** attacker action from S1 Missions 1–5 and S2 Missions 1–5 to ATT&CK techniques (ID and name), each with its **evidence reference**, in `SOC/S3/m1/mapping.csv`:

```csv
technique_id,technique_name,tactic,behaviour,evidence
T1110.003,Password Spraying,Credential Access,"spray across many accounts from one IP","S1/m1 spray-window query"
T1078,Valid Accounts,"Defense Evasion,Persistence","logon success after spray","S1/m1 first-success query"
```

2. Build a **Navigator layer** (`kfl-observed.json`) marking observed techniques, and a second layer from your S1 coverage matrix (what you can see). A Navigator layer is plain JSON you can write by hand:

```json
{"name": "KFL observed (S1+S2)", "domain": "enterprise-attack",
 "techniques": [
   {"techniqueID": "T1110.003", "score": 100, "comment": "Lagos spray, S1/m1"},
   {"techniqueID": "T1059.001", "score": 100, "comment": "Accra encoded PS, S1/m2"},
   {"techniqueID": "T1071.004", "score": 100, "comment": "DNS tunnel, S2/m4"}
 ]}
```

Load it into ATT&CK Navigator to see the observed techniques lit across the matrix — and the empty columns where KFL has no visibility.
3. Choose and justify the **10 techniques to detect first** (relevance, visibility, impact) in `priorities.md`.
4. Run `lil-check soc-s3-m1` (it validates the technique IDs against the current ATT&CK version and checks that every mapping carries evidence).

**Try it yourself:** take one action — "IT's signed deployment agent launched PowerShell to install software" — and one attacker action — "Excel launched an encoded PowerShell one-liner that downloaded a file". Both involve `powershell.exe`. Write the ATT&CK mapping for each and explain in one line why only the second maps to T1059.001 *as a detection target*, even though the binary is identical.

## Common mistakes

- Mapping by tool presence. "powershell.exe appears" is not T1059.001; the legitimate admin use of PowerShell is not an attack, and mapping it inflates both your noise and your false sense of coverage.
- Mapping one action to exactly one technique. A phishing-to-execution chain is several techniques; collapsing it loses the steps a detection could catch.
- Mapping with no evidence. A technique in your list with no event, log line or query behind it is a guess; `lil-check` (and any reviewer) will reject it.
- Claiming coverage for techniques you cannot see. If the log-source map says you have no process-command-line data on a host, the technique that needs it is a collection gap, not a detection you can write.
- Using stale technique IDs. ATT&CK is versioned and revised; a retired or renumbered ID fails validation — check against the current matrix.

## Go deeper

ATT&CK's real power in a SOC is as a *common language*: your mapping, a threat-intel report, and a vendor's product all refer to T1059.001, so coverage conversations, detection roadmaps and budget requests can be precise instead of vague. This is also why interviewers so often hand a candidate a scenario and ask them to map it — fluency in tactics and techniques is treated as a baseline SOC skill.

The prioritisation step is where junior and senior analysts diverge. A junior engineer writes rules for whatever is easy; a senior one writes them where *relevance × visibility × impact* is highest, and converts the high-relevance-but-no-visibility cells into a data-collection argument. That is the same log-source-map thinking from S1's proof, now driving the detection roadmap: you detect what matters and you can see, and you make the business case for the visibility you lack.

**Think it through:** a technique is highly relevant to your sector and high-impact, but your log-source map shows you have zero visibility into it. Does it go on your top-ten detection list? *(No — you cannot write a rule for data you do not collect. It goes on a separate, equally important list: data-collection recommendations, with the business case for the logging that would let you detect it. Putting it on the detection list would produce a rule that can never fire — the exact "never fired" failure S3 m3 exists to prevent.)*

## Check yourself

1. In ATT&CK, what are tactics versus techniques?
2. What does T1110.003 refer to?
3. On what basis should you map an action to a technique?
4. Why does one attacker action often map to several techniques?
5. A high-relevance, high-impact technique has no visibility in your logs. Detection rule or not — and where does it go?

**Answers.**
1. Tactics are the attacker's goals (the matrix columns); techniques are the specific ways those goals are achieved.
2. Password Spraying — a sub-technique of T1110 Brute Force.
3. On observed behaviour with cited evidence, not on tool names or alert titles.
4. Because a single action (e.g. an Excel macro running an encoded PowerShell downloader) realises several distinct behaviours — malicious file, PowerShell execution, obfuscation, tool ingest — each its own technique.
5. Not a detection rule — you cannot detect what you do not collect; it goes on the data-collection recommendations list with the business case for the needed logging.

## Your variation

A colleague mapped "used PowerShell" to T1059.001 for every event mentioning `powershell.exe`, including IT's signed admin scripts. In four sentences, explain what is wrong with mapping this way and what it does to both the noise and the coverage claim.

## Workplace note

ATT&CK is the shared language of SOC analysts, threat-intelligence teams and security vendors alike, and coverage maps built on it drive detection roadmaps and budget. An analyst who maps rigorously — behaviour not tools, evidence for every mapping, visibility-aware priorities — produces a detection plan a world-class organisation can fund and defend, rather than a pile of rules that flag admins and miss attackers.
