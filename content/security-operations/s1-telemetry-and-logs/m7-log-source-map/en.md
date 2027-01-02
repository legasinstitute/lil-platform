---
id: m7-log-source-map
lang: en
title: "Building a log-source map (Module S1 proof)"
minutes: 240
outcomes:
  - "Inventory an organisation's log sources: what each records, where it lives, retention, format and owner."
  - "Map log sources to the questions and MITRE ATT&CK techniques they can answer, and find the gaps."
  - "Write a log-source guide another analyst can pick up and use on shift."
  - "Turn blind spots into prioritised, costed recommendations."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S1 proof — the KFL log-source guide

New analysts waste their first two weeks finding out where the logs are and what they actually contain. I want you to write the guide you wish you had had on day one: every KFL log source, what it can prove, how to reach it, and — just as important — what we cannot see. This is your Module S1 proof. It is the document the next person reads before they touch a single alert.

## Before you begin

This mission has no new dataset and no new tool. It is a **project** that assembles everything from Missions 1–7 into one professional deliverable, exactly as a real SOC builds and maintains a data-source inventory. You will use the six datasets you already worked: Windows events (m1), Sysmon (m2), Linux auth (m3), web logs (m4), cloud audit (m5) and the DuckDB queries from m6.

The kit provides one new reference file:

```console
$ head -20 SOC/S1/m7/kfl-environment.md
# Kwame Foods Ltd — systems and logging
Offices: Freetown (HQ), Accra, Lagos, Nairobi. Cloud: AWS + Microsoft 365.
Lagos: 2 Windows domain controllers, ~400 staff laptops (Windows), Sysmon on servers only...
```

The one idea to hold: **a SOC's real capability is not its tools but its honest answer to "what can we see, and what are we blind to?"** Every mature security team keeps a living document that maps each log source to the questions it can answer and the ATT&CK techniques it can detect — and marks, in plain sight, the techniques nothing covers. That map is what turns "we think we're secure" into "here is exactly what we would and would not catch, and here is what the next £5,000 of logging should buy." Writing it is the skill that separates an analyst who runs queries from one who runs a SOC.

## Concept

A **log-source map** (data-source inventory) records, for each source, a fixed set of fields. Using one row per source makes the guide scannable on shift:

| Field | Example (Windows Security, Lagos DCs) |
|---|---|
| Source | Windows Security, Lagos domain controllers |
| Records | logons (4624/4625), Kerberos (4768/4769), account & group changes (4720/4728) |
| Does NOT record | process command lines (4688 CL audit off), PowerShell script blocks |
| Format & access | EVTX → forwarded to the log store as JSON; DuckDB path `SOC/S1/m1/`; SIEM index `win-sec` |
| Retention | 90 days hot, 1 year archive |
| Volume | ~2 million events/day |
| Owner & contact | IT Lagos (Tunde Adeyemi) |
| Time zone & clock | UTC, NTP from the DC |
| Key fields | TargetUserName, IpAddress, LogonType, SubStatus |
| Answers questions like | "Who logged on where, how, from where — and what failed first?" |
| ATT&CK coverage | T1078 Valid Accounts, T1110 Brute Force, T1136 Create Account, T1098 Account Manipulation, T1070.001 Clear Windows Event Logs |

### Coverage and gaps

Map your sources to **MITRE ATT&CK** techniques. ATT&CK is the industry-standard catalogue of what attackers do, organised as tactics (the goal: Initial Access, Persistence, Exfiltration…) and techniques (the method, each with an ID like `T1110`). For each technique you care about, ask which of your sources would record it, and mark coverage **full**, **partial** or **none**. A matrix of techniques (rows) against sources (columns) makes your blind spots visible at a glance — the rows that are all "none" are where an attacker could operate unseen.

### Make it usable

A guide nobody reads is wasted work. Open with a one-page overview — a diagram of the four offices and the cloud, and which sources each produces — then one section per source with two **example queries that actually ran** on the S1 datasets, and a short "gotchas" note (time-zone quirks, proxy IPs in `X-Forwarded-For`, the `KFL\user` vs `user@kfl.example` name-format split from m6). One source section looks like this:

```markdown
## Windows Security (Lagos DCs)
Records: 4624/4625 logons, 4768/4769 Kerberos, 4720/4728 account & group changes.
Does NOT record: process command lines (4688 CL audit off); PowerShell script blocks.
Access: DuckDB SOC/S1/m1/*.jsonl | SIEM index win-sec | retention 90d hot / 1y archive.
Gotchas: times are UTC; svc accounts log type 3 nightly from the backup server (not an attack).
Example query: spray window -> GROUP BY minute,IpAddress HAVING distinct accounts > 20.
ATT&CK: T1110, T1078, T1136, T1098, T1070.001.
```

Keep the whole thing in Git and review it quarterly, because systems change and a stale map is worse than none. Once `coverage.csv` exists you can summarise the whole map in one query — how many techniques each source fully covers, partly covers, or misses:

```sql
WITH u AS (
  UNPIVOT read_csv_auto('coverage.csv')
  ON COLUMNS(* EXCLUDE (technique_id, technique_name)) INTO NAME source VALUE level)
SELECT source,
       count(*) FILTER (WHERE level = 'full')    AS full_cover,
       count(*) FILTER (WHERE level = 'partial') AS partial_cover,
       count(*) FILTER (WHERE level = 'none')    AS no_cover
FROM u GROUP BY source ORDER BY full_cover DESC;
```

The source with the most `none` rows on techniques that matter is where your next logging pound should go.

**Interactive:** Every log source as a beacon across the four offices and the cloud — some blazing, some dim, and the dark patches where nothing is watching at all.

## Watch it done

Wanjiru opens the guide she wrote when the Nairobi SOC stood up, and walks through its shape rather than its full content:

- **The overview diagram** — four offices, AWS and M365, with arrows showing which log sources flow to the central store and which (the Accra branch switches, at that time) did not flow at all.
- **The Windows DC section** — the field table above, then three DuckDB queries lifted straight from her m1 work: top EventIDs, the spray-window query, first success from a spraying IP.
- **The Gaps table** — five rows. The top row, "no process-command-line visibility on finance laptops (T1059 blind)", is the one that won budget for Sysmon on the finance fleet the next quarter.

"This document," she says, "is why, when the board asked 'could we detect ransomware staging?', I could answer in one sentence instead of a week of guessing. Write it so the next analyst can do the same."

## Lab: Module S1 proof

Use `SOC/S1/m7/kfl-environment.md` and everything from Missions 1–7. Build a small Git repository with these deliverables.

1. **`kfl-log-source-guide.md`** — an overview diagram (Mermaid or an image) and a section for **at least eight** log sources using the full field table above. The eight should span Windows (m1), Sysmon (m2), Linux auth (m3), web (m4), cloud/CloudTrail (m5), plus M365/Entra, firewall, and DNS.
2. **Two example queries per source** that you actually ran against the S1 datasets (DuckDB for the data you have; a written SIEM-style query for sources the kit only describes). Each must be runnable or clearly marked as illustrative.
3. **`coverage.csv`** — at least **20** ATT&CK techniques (ID and name) as rows, your sources as columns, each cell `full`, `partial` or `none`:

```csv
technique_id,technique_name,windows_sec,sysmon,linux_auth,web,cloudtrail,m365,firewall,dns
T1110,Brute Force,full,none,full,partial,partial,full,none,none
T1059.001,PowerShell,none,full,none,none,none,none,none,none
T1048,Exfiltration Over Alternative Protocol,none,partial,none,partial,partial,none,full,full
```

4. **"Gaps and recommendations"** — the five most important blind spots (the rows closest to all-`none` on techniques that matter), each with why it matters and a **prioritised, costed** recommendation (what to deploy, roughly what it costs, what it would then cover).
5. Run `lil-check soc-s1-proof`, then submit the repository for tutor review against the S1 rubric.

**Try it yourself:** before you build the full matrix, fill one column — Sysmon — for five techniques (T1059.001 PowerShell, T1055 Process Injection, T1047 WMI, T1053 Scheduled Task, T1078 Valid Accounts). You will find Sysmon is `full` or `partial` for the first four and `none` for the last. Explain in one line why an endpoint tool is blind to "valid accounts" used legitimately-looking — it is the same reason m1 needed the spray-window logic rather than a single bad login.

## Common mistakes

- Listing sources without the "does NOT record" field — the blind spots are the most valuable part; a guide that only says what you *can* see quietly lies about coverage.
- A coverage matrix with no `none` cells. Real environments always have gaps; an all-`full` matrix means you did not look hard enough, not that you are fully covered.
- Queries that were never run. "Illustrative" queries with a typo teach the next analyst a broken habit; test every one you can against the real datasets.
- Gaps with no cost or priority — "we should get an EDR" is not actionable; "deploy Sysmon to the 400 finance laptops, ~2 days of effort, covers T1059/T1055/T1053" is.
- Writing it once and never reviewing. Put a review date in the document and in the repo's issue tracker.

## Go deeper

ATT&CK also defines **data sources** and **data components** (for example "Logon Session: Logon Session Creation", "Process: Process Creation", "Command: Command Execution"). Mapping your log sources to *these* rather than straight to techniques is how large SOCs reason about coverage, because one data component (process creation) underpins dozens of techniques at once — so deploying the source that provides it (Sysmon Event ID 1, or 4688 with command-line auditing on) lights up a whole block of the matrix in one move. Framing your gap recommendations around data components, not individual techniques, is what makes them cost-effective.

The honest-coverage discipline has a name in incident reporting: you never say "the attacker did not do X", only "we have no evidence the attacker did X, and here is what we could and could not have seen." Your log-source map is the document that lets you write that sentence truthfully — which is why building it now, before any incident, is the foundation for Modules S3 (detection) and S4 (incident handling).

**Think it through:** your matrix shows T1048 (Exfiltration Over Alternative Protocol) as `partial` on web and `full` on firewall, but the firewall logs are retained only 7 days. An investigation opens 3 weeks after a suspected exfiltration. What is your *real* coverage of T1048 for this incident, and what does that tell you about a field people often leave off the map? *(Real coverage is effectively `none` — the one source that could prove it has already rotated away. Retention is part of coverage, not a separate detail: a source you cannot query for the period in question does not cover the technique for that investigation.)*

## Check yourself

1. Why must a log-source map state what each source does NOT record?
2. What does mapping sources to ATT&CK give you that a plain list of sources does not?
3. Why is retention part of coverage, not a separate administrative detail?
4. Your coverage matrix has no `none` cells anywhere. What does that most likely mean?
5. Why frame gap recommendations around ATT&CK data components rather than individual techniques?

**Answers.**
1. Because the blind spots are what you cannot prove; a map that hides them leads analysts and management to believe in coverage that does not exist, producing false assurance in exactly the moment it matters.
2. It tells you which attacker behaviours you could actually detect and which you are blind to, turning "we have logs" into "we would catch T1110 and T1136 but not T1059" — the basis for detection engineering and budget.
3. Because investigations routinely start weeks after the attack; a source with 7-day retention does not cover a technique for a 3-week-old incident, so retention directly determines real, per-investigation coverage.
4. That you did not look hard enough — every real environment has gaps, so an all-`full` matrix reflects optimism or missing techniques in the rows, not genuine total coverage.
5. Because one data component (e.g. process creation) underpins many techniques at once, so a recommendation framed around it covers a whole block of the matrix for one deployment — far more cost-effective than chasing techniques one at a time.

## Your variation

Wanjiru can fund exactly one new log source this year. Using your own coverage matrix, make the case for one — in five sentences — naming the technique rows it would move from `none`/`partial` to `full`, the rough cost, and why it beats the next-best candidate.

## Workplace note

Mature SOCs keep exactly this kind of data-source inventory and ATT&CK coverage map; it drives budget decisions, detection engineering and honest incident reporting. When a regulator, an auditor or a board member asks "would we have detected this?", the log-source map is what lets a professional answer precisely instead of hopefully. Being able to say exactly what you can and cannot see — and having written it down before you needed it — is the mark of a SOC that a world-class organisation can trust.
