---
id: m2-writing-sigma-rules
lang: en
title: "Writing Sigma rules"
minutes: 180
outcomes:
  - "Write valid Sigma rules: logsource, detection selections, conditions, metadata and ATT&CK tags."
  - "Use field modifiers (contains, startswith, endswith, all, re, base64offset) correctly."
  - "Convert rules to a query language with sigma-cli and understand backend limits."
  - "Recognise what Sigma alone cannot express (aggregations) and where that work goes."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Rules that survive a SIEM change

KFL may move to a different SIEM next year. If our detections are written in one vendor's query language, we rewrite every one of them — months of work and a coverage gap while we do it. Sigma is a vendor-neutral format: write the rule once, convert it to whichever SIEM we run. Write your first rules for the top techniques you chose in Mission 1.

## Before you begin

The lab installs `sigma-cli` (pinned) and writes rules under `SOC/S3/rules/`. You will validate with `sigma check` and convert with `sigma convert`; the kit adds `lil-check sigma-test` to run a rule against the S1/S2 JSONL datasets (you use that heavily in Mission 3).

```console
$ pip install --break-system-packages "sigma-cli==1.0.4"
$ sigma version
sigma-cli 1.0.4
```

The one idea to hold: **a Sigma rule is a portable, readable statement of "look for these fields with these values in this kind of log" — and the skill is expressing attacker behaviour in it precisely enough to catch the attack and nothing else.** The format is simple YAML; the craft is in the `logsource` (which logs), the `selection` maps (field/value conditions, with lists meaning OR and co-located fields meaning AND), the modifiers (`contains`, `endswith`, `base64offset`), and the `condition` that ties selections together. Because a backend converts the same rule to Splunk, Elastic or Sentinel, you write the logic once — but you must know what each backend can and cannot do, because some things (counting events over time) Sigma does not express on its own.

## Concept

**Sigma** is an open, YAML-based detection-rule format maintained by SigmaHQ. A rule says *what to look for in which logs*; **backends** in `sigma-cli`/pySigma convert it to Splunk SPL, Elastic queries, Microsoft Sentinel KQL and others. A complete rule:

```yaml
title: Office Application Spawning a Script Interpreter
id: 7b1f6c2e-0d4a-4e8b-9a51-2f3c8d9e1a10
status: experimental
description: Detects Word, Excel or PowerPoint starting cmd, PowerShell or a script host, typical of a malicious document.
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

### The key parts

- **logsource** — `product`, `category` (process_creation, network_connection, dns_query, file_event…) or `service` (security, sysmon, sshd, cloudtrail). This decides which events the rule is evaluated against.
- **detection** — named **selections**, each a map of field → value. Within one selection, a **list** of values means **OR**; **several fields** in the same map means **AND**.

| Modifier | Effect |
|---|---|
| `\|contains` | value appears anywhere in the field |
| `\|startswith` / `\|endswith` | value at the start / end (paths!) |
| `\|all` | every value in the list must match |
| `\|re` | value is a regular expression |
| `\|base64offset\|contains` | match a base64-encoded string at any alignment |
| `\|cidr` | IP falls in a CIDR range |

- **condition** — combine selections with `and`, `or`, `not`, `1 of selection_*`, `all of them`.
- **Metadata** — a unique `id` (UUID), `status`, `level`, ATT&CK `tags`, `falsepositives`, `references`.
- **Aggregations** — counts over time ("20 failed logons in 5 minutes") are **not** expressible in a basic Sigma rule; they go in **Sigma correlation rules** or are left to the SIEM. Always check what your backend supports.

### Tools

```bash
sigma check SOC/S3/rules/                       # validate syntax + metadata
sigma plugin install splunk
sigma convert -t splunk -p sysmon SOC/S3/rules/office_spawns_interpreter.yml
```

That conversion turns the portable rule into the target SIEM's own query language — the same logic, now runnable in Splunk:

```text
$ sigma convert -t splunk -p sysmon SOC/S3/rules/office_spawns_interpreter.yml
(ParentImage="*\\WINWORD.EXE" OR ParentImage="*\\EXCEL.EXE" OR ParentImage="*\\POWERPNT.EXE")
  (Image="*\\cmd.exe" OR Image="*\\powershell.exe" OR Image="*\\wscript.exe" OR Image="*\\mshta.exe")
```

You wrote the rule once; the backend produced the vendor query — write it again for Elastic or Sentinel by changing only `-t`. SigmaHQ's public rules are released under the **Detection Rule License (DRL)** — reuse them with the attribution the licence requires.

**Interactive:** A Sigma rule and the events it matches. The rule grows line by line on the left; on the right, watch which of five events it catches as each selection is added.

## Watch it done

Wanjiru writes three rules from her Mission-1 priorities: the Office-spawns-interpreter rule above; "Security event log cleared" (`service: security`, `EventID: 1102`); and "New member added to local Administrators" (`EventID: 4732`, `TargetUserName: Administrators`). She runs `sigma check` (all valid), converts each to Splunk and to the kit's DuckDB-SQL target to see what the backend emits, and immediately flags the third: it will be noisy during laptop onboarding, when IT legitimately adds local admins — a Mission-4 tuning job, noted now so it is not forgotten.

## Lab

1. Install the **pinned** `sigma-cli` version from the SOC kit.
2. Write **at least five rules** in `SOC/S3/rules/` for techniques from your Mission-1 priorities, covering **at least three log sources** (Windows Security, Sysmon, Linux auth, web, CloudTrail). For example, an encoded-PowerShell rule using the base64 modifier:

```yaml
title: Encoded PowerShell Command Line
id: c4e2a1b8-3f6d-4a92-8c17-5b0e9d2a7f41
status: experimental
logsource: {product: windows, category: process_creation}
detection:
  selection:
    Image|endswith: '\powershell.exe'
    CommandLine|contains:
      - ' -enc '
      - ' -EncodedCommand '
  condition: selection
tags: [attack.execution, attack.t1059.001, attack.t1027]
falsepositives: [Some management tooling uses -EncodedCommand; filter by signer/path]
level: high
```

3. Each rule must pass `sigma check`, carry a **fresh UUID**, ATT&CK `tags`, `falsepositives` and `level`.
4. Convert each rule to **one** SIEM language of your choice and save the output beside it.
5. Run `lil-check soc-s3-m2` (validates structure and metadata and runs each rule against a small sample).

**Try it yourself:** write a one-line rule body that matches a Linux `sshd` "Accepted password" event (`service: sshd`). Then explain why you cannot, in that same basic rule, express "…from an IP that had 100+ failed logons in the previous 10 minutes" — and name where that logic has to live instead.

## Common mistakes

- Matching full paths with `|contains` instead of `|endswith`. `Image|contains: 'powershell.exe'` also matches `evil-powershell.exe-loader`; `|endswith: '\powershell.exe'` is what you usually want.
- Reusing a UUID. Copy-pasting a rule and leaving its `id` means two rules collide; every rule needs a fresh UUID.
- Forgetting the log source product/category. A rule with the wrong `logsource` is evaluated against the wrong events and silently never matches.
- Expecting aggregation in a basic rule. "N events in M minutes" is a correlation rule or SIEM job, not a field match — writing it as a selection will not work.
- Shipping without `falsepositives` and `level`. These are not decoration; they tell the next engineer and the triaging analyst how to treat the alert, and `lil-check` requires them.

## Go deeper

Detection engineering is one of the fastest-growing SOC specialisms, and Sigma is central to it precisely because of portability: most SIEMs and many EDR platforms can import Sigma or ingest its converted output, so a library of well-written Sigma rules is an asset that survives a vendor change — which is the whole point of Wanjiru's ticket. The flip side is that portability is only as good as the backend: a rule using a modifier or a correlation the target SIEM cannot express will convert imperfectly or not at all, so "write once, run anywhere" is a goal you verify per backend, not a guarantee.

The base64 modifier deserves a second look, because it connects straight back to S1's Sysmon mission. There you decoded an encoded PowerShell command by hand; `|base64offset|contains` lets a rule find the encoded string *in the log* at any byte alignment, so you can detect the obfuscated command without decoding every event first. That is the detection-engineering move: take a manual investigative insight and turn it into a rule that fires automatically.

**Think it through:** your Office-spawns-interpreter rule is converted to two SIEMs; on one it works, on the other the conversion warns that a modifier is unsupported. Is the rule wrong? *(No — the rule is valid Sigma; the gap is in that backend's capabilities. The fix is a backend/pipeline choice — adjust the processing pipeline, use a supported equivalent, or accept a documented limitation for that SIEM — not a rewrite of the rule's logic. This is exactly why you check every backend rather than assuming "vendor-neutral" means "identical everywhere".)*

## Check yourself

1. In a Sigma `detection`, what does a list of values within one selection mean, and what do several fields in one map mean?
2. Which modifier matches a base64-encoded string at any alignment?
3. Why use `|endswith: '\powershell.exe'` rather than `|contains: 'powershell.exe'`?
4. Why can a basic Sigma rule not express "20 failed logons in 5 minutes", and where does that go?
5. Name three metadata fields every shippable rule should carry and why.

**Answers.**
1. A list within one selection means OR (any value matches); several fields in one map means AND (all must match).
2. `|base64offset|contains`.
3. Because `|contains` also matches names like `evil-powershell.exe-loader`; `|endswith` with the path separator anchors to the real executable name.
4. Because a basic rule matches fields on single events and cannot count across events/time; that logic belongs in a Sigma correlation rule or the SIEM.
5. A unique `id` (UUID) so rules do not collide, ATT&CK `tags` so coverage is trackable, and `level`/`falsepositives` so the rule is triaged and tuned correctly (any three of these, with reasons).

## Your variation

Rewrite the Office-spawns-interpreter rule so it also catches a **renamed** copy of PowerShell (e.g. `svchost-helper.exe` that is really PowerShell). Which Sysmon field would you match on instead of `Image`, and why does that field resist renaming?

## Workplace note

Rules are code: they need unique IDs, versions, reviews and tests, and a good Sigma library is one of the most portable, most reusable assets a SOC owns. An engineer who writes precise, well-tagged, backend-aware Sigma — and who knows what Sigma cannot do on its own — is doing work that transfers directly to almost any security team in the world.
