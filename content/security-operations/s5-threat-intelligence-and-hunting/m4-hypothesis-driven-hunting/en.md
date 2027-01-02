---
id: m4-hypothesis-driven-hunting
lang: en
title: "Hypothesis-driven hunting"
minutes: 240
outcomes:
  - "Write a testable hunting hypothesis from intelligence."
  - "Hunt behaviour with stacking, long-tail analysis and beacon timing."
  - "Find compromise that indicator sweeps miss."
  - "Report 'not found' honestly, with the visibility that backs it."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** What the indicators missed

The report says GRAIN TIDE changes domains every few weeks. If they hit another office with new infrastructure, our sweep found nothing — because the sweep only knows last month's domains. Hunt the *behaviour*: scheduled tasks running `rundll32` on DLLs in AppData, and steady 5-minute HTTPS beacons. Prove or disprove it across the whole fleet, and show me your method.

## Before you begin

The lab gives you fleet-wide Sysmon process events and proxy logs. You hunt with DuckDB — stacking (frequency analysis) and beacon-timing, the same CV measure from Section S2.

```console
$ duckdb -c "SELECT count(DISTINCT Computer) FROM read_json_auto('SOC/S5/fleet/sysmon-process.jsonl')"
┌──────────┐
│  hosts   │
│   412    │
└──────────┘
```

The one idea to hold: **hunting starts from a specific, testable hypothesis and searches for behaviour the attacker cannot cheaply change — which is how you catch the compromise a sweep misses.** When GRAIN TIDE rotates to a new domain, the indicator sweep goes blind, but the *behaviour* (a scheduled task running rundll32 on a DLL in AppData, a 5-minute beacon) stays the same because it is expensive to change — the top of the Pyramid of Pain. The method is frequency analysis: stack values across the whole fleet and read the long tail, because malicious persistence is rare and rare things surface as outliers among thousands of identical benign ones. And a hunt that finds nothing is still a result — provided you can show you had the visibility to have found it.

## Concept

**Threat hunting** is a proactive, human-led search for attacker activity that existing detections missed. It starts from a **hypothesis**: specific, testable, grounded in intelligence or knowledge of the environment.

> If GRAIN TIDE has persistence at KFL, we will see `schtasks /create` whose action runs `rundll32.exe` on a DLL under a user's `AppData` folder, followed by regular outbound HTTPS to a rarely-visited domain.

### Techniques

- **Stacking (frequency analysis)** — count values across the fleet (task names, command patterns, parent processes) and read the **long tail**: things seen on one or two hosts.
- **Baselining** — compare against what is normal at KFL (GoogleUpdate, OneDrive, KFL Inventory tasks).
- **Beacon analysis** — for each host and domain, take the gaps between connections; a small spread around a steady mean (e.g. 300 s, CV under ~20%) on a rare domain suggests a beacon.
- **Pivoting** — from a hit, to its host's other activity, to new indicators, to other hosts.

```sql
-- stack scheduled-task actions that run rundll32; read the long tail (few hosts)
SELECT regexp_extract(CommandLine, '/tr "([^"]+)"', 1) AS action,
       count(DISTINCT Computer) AS hosts, count(*) AS n
FROM read_json_auto('SOC/S5/fleet/sysmon-process.jsonl')
WHERE Image ILIKE '%schtasks.exe' AND CommandLine ILIKE '%/create%'
GROUP BY 1 ORDER BY hosts;

-- beacon timing per host and domain
WITH x AS (
  SELECT host, domain, time::TIMESTAMP AS t,
    epoch(time::TIMESTAMP) - epoch(lag(time::TIMESTAMP) OVER (PARTITION BY host, domain ORDER BY time)) AS gap
  FROM read_json_auto('SOC/S5/fleet/proxy.jsonl'))
SELECT host, domain, count(*) AS n, median(gap) AS med, stddev(gap) / avg(gap) AS cv
FROM x WHERE gap IS NOT NULL GROUP BY 1, 2 HAVING n > 200 ORDER BY cv LIMIT 10;
```

### Outcomes

A hunt ends with findings (or a documented "not found"), new indicators, new detections, and data gaps. **A hunt that finds nothing but proves visibility is still valuable** — it converts "we don't think so" into "we looked, here is how, and it is not here."

**Interactive:** Beacon or browsing? No alarm has sounded — just a suspicion and a sentence that can turn out wrong.

## Watch it done

Wanjiru stacks scheduled-task actions across 412 hosts: thousands of GoogleUpdate and OneDrive tasks, a few KFL Inventory tasks, and two odd ones — each on a *single* host. `ParcelLabelPrinter` on LOS-OPS-07 and `OneDriveSyncCheck` on NBO-OPS-02, both running `rundll32` on a DLL under `AppData\Roaming\Microsoft`. The *real* OneDrive task runs an `.exe` from `AppData\Local` — so the name is a disguise. Beacon analysis then shows NBO-OPS-02 posting to `status-relay.test` about every 300 seconds — a domain **not** in the report. The stacking query sorted ascending by host count puts the attacker's persistence at the very top of the table — the long tail, one host each — with the benign bulk far below:

```text
scheduled-task action                                              hosts
rundll32 ...\AppData\Roaming\Microsoft\p.dll,Run (ParcelLabelPrinter)   1   <- LOS-OPS-07
rundll32 ...\AppData\Roaming\Microsoft\s.dll,Run (OneDriveSyncCheck)    1   <- NBO-OPS-02
C:\Program Files\Google\update.exe (GoogleUpdate)                    380   benign, everywhere
```

New infrastructure, same behaviour: exactly what the sweep could never have found, and exactly what the hypothesis predicted.

## Lab

1. Write your hypothesis at the top of `SOC/S5/m4/hunt-notes.md`.
2. Stack scheduled-task creations and `rundll32` command lines in `SOC/S5/fleet/sysmon-process.jsonl`; identify the outliers.
3. Run beacon analysis on `proxy.jsonl`; record the interval (seconds) and jitter for each beacon.
4. Write `SOC/S5/m4/hunt-findings.csv` (`host,evidence,technique`) and `SOC/S5/m4/new-indicators.csv` (`type,value,evidence`).
5. Run `lil-check soc-s5-m4`.

**Try it yourself:** run the stacking query and sort by `hosts` ascending. The benign tasks (GoogleUpdate, OneDrive) sit on hundreds of hosts; the malicious ones sit on one each. Write the one-line rule of thumb this gives you about where in a frequency table attacker persistence tends to appear — and why "common = safe" is usually (but not always) true.

## Common mistakes

- A vague hypothesis. "We might be hacked" cannot be tested; "schtasks /create running rundll32 on a DLL in AppData, then a rare-domain beacon" says exactly what to look for and where.
- Sorting the stack the wrong way. Attacker persistence hides in the long tail (one or two hosts), so sort ascending by host count; sorting by `n` descending buries it under benign bulk.
- Calling every rare task malicious. The long tail also holds legitimate one-off admin tasks; you still confirm with the detail (rundll32 on a Roaming DLL vs a signed exe) before concluding.
- Reporting findings with no method. A hunt's value is its repeatability; findings without the queries cannot be rerun next quarter or trusted by a reviewer.
- Treating "not found" as failure. A hunt that proves you *could* have seen the behaviour and did not is a real, valuable result — provided you show the visibility.

## Go deeper

Hunting is the activity that most distinguishes a senior analyst, because it is proactive and hypothesis-led rather than alert-driven: nothing is flashing red, and the analyst decides — from intelligence and knowledge of the environment — what to go looking for. The discipline that makes it rigorous rather than a fishing trip is the testable hypothesis written *before* the hunt, so the outcome is a clear prove/disprove rather than a vague rummage that always finds "something suspicious." This is why employers value a hunter who writes the hypothesis down, shows the queries, and reports "not found" honestly — it demonstrates method, not luck.

Stacking works because of an asymmetry the attacker cannot easily escape: legitimate enterprise software is everywhere (the same GoogleUpdate task on every laptop), while attacker persistence is, by nature, rare — it is on the machines they compromised, which are few. So counting across the fleet and reading the long tail turns "needle in a haystack" into "the two rows at the bottom of the table." The limit of the technique is its converse — an attacker who blends in by naming their task `OneDriveSyncCheck` will not stand out by *name*, which is why you confirm with behaviour (rundll32 on a Roaming DLL) rather than trusting the label, exactly as the worked example does.

**Think it through:** your beacon query flags a host posting to a rare domain every 300 s with ~11% jitter. The sweep from Mission 3 never mentioned this domain. Is that a contradiction, and which result do you trust? *(No contradiction — it is the whole point of hunting. The sweep only knew last month's reported domains; GRAIN TIDE rotates infrastructure, so new-domain C2 is invisible to a sweep but visible to a behavioural hunt. You trust the hunt here: the behaviour (steady low-jitter beacon to a rarely-visited domain, on one host, alongside the AppData rundll32 task) is the durable signal, and you add the new domain to new-indicators.csv so the next sweep — and the detection rule in Mission 5 — will catch it too.)*

## Check yourself

1. What makes a good hunting hypothesis?
2. How does stacking help, and which way do you sort to find persistence?
3. What does a beacon with ~20% jitter around 300 s look like in the interval data?
4. Why can a hunt find compromise that an indicator sweep cannot?
5. Why is "not found" a valid hunt result?

**Answers.**
1. It is specific and testable with available data — it says what you expect to see (e.g. rundll32 run by a scheduled task from AppData, then a rare-domain beacon) and where, so the outcome is a clear prove/disprove.
2. It surfaces rare values in the long tail; sort ascending by host count, because attacker persistence is on few hosts while benign software is on many.
3. A tight cluster of gaps between roughly 240 and 360 seconds — jitter widens the cluster but does not destroy the regularity.
4. Because sweeps only know the already-reported indicators, which the attacker rotates; hunting targets the behaviour, which is expensive to change, so it catches new infrastructure running the same TTPs.
5. Because a hunt that confirms you had the visibility and the behaviour is not present converts "we don't think so" into a documented, dated negative — genuinely valuable and honest about coverage.

## Your variation

Write one more hypothesis about GRAIN TIDE that this dataset *cannot* test, and name the specific data you would need to test it (and why the current data falls short).

## Workplace note

Hunting is how senior analysts find what the tools miss, and employers look for hunters who write a clear, testable hypothesis, show their queries so the work can be rerun, and report "not found" honestly with the visibility behind it. The move from alert-queue triage to hypothesis-driven hunting is the step that marks an analyst as ready for the most skilled work a SOC does.
