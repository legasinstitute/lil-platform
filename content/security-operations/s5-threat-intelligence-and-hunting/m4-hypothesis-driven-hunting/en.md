---
id: m4-hypothesis-driven-hunting
lang: en
title: "Hypothesis-driven hunting"
minutes: 240
outcomes:
  - "Write a testable hunting hypothesis from intelligence."
  - "Hunt behaviour with stacking, long-tail analysis and beacon timing."
  - "Find compromise that indicator sweeps miss."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** What the indicators missed

The report says GRAIN TIDE changes domains every few weeks. If they hit another office with new infrastructure, our sweep found nothing. Hunt the behaviour: scheduled tasks running rundll32 on DLLs in AppData, and steady 5-minute HTTPS beacons. Prove or disprove it across the fleet.

## Concept

**Threat hunting** is a proactive, human-led search for attacker activity that existing detections missed. It starts from a **hypothesis**: specific, testable, based on intelligence or knowledge of the environment.

> If GRAIN TIDE has persistence at KFL, we will see `schtasks /create` whose action runs `rundll32.exe` on a DLL under a user's `AppData` folder, followed by regular outbound HTTPS to a rarely visited domain.

**Techniques**

- **Stacking (frequency analysis)**: count values across the fleet (task names, command patterns, parent processes) and read the **long tail**: things seen on one or two hosts.
- **Baselining**: compare with what is normal at KFL (GoogleUpdate, OneDrive, KFL Inventory tasks).
- **Beacon analysis**: for each host and domain, take the times between connections; a small spread around a steady mean (for example 300 s, standard deviation under 20%) on a rare domain suggests a beacon.
- **Pivoting**: from a hit, to its host's other activity, to new indicators, to other hosts.

```sql
-- Stack scheduled task actions that run rundll32
SELECT regexp_extract(CommandLine, '/tr "([^"]+)"', 1) AS action, count(DISTINCT Computer) hosts, count(*) n
FROM read_json_auto('SOC/S5/fleet/sysmon-process.jsonl')
WHERE Image ILIKE '%schtasks.exe' AND CommandLine ILIKE '%/create%' GROUP BY 1 ORDER BY hosts;

-- Beacon timing per host and domain
WITH x AS (SELECT host, domain, time::TIMESTAMP t,
  epoch(time::TIMESTAMP) - epoch(lag(time::TIMESTAMP) OVER (PARTITION BY host, domain ORDER BY time)) gap
  FROM read_json_auto('SOC/S5/fleet/proxy.jsonl'))
SELECT host, domain, count(*) n, median(gap) med, stddev(gap) / avg(gap) cv
FROM x WHERE gap IS NOT NULL GROUP BY 1, 2 HAVING n > 200 ORDER BY cv LIMIT 10;
```

**Outcomes**: a hunt ends with findings (or a documented "not found"), new indicators, new detections, and data gaps. A hunt that finds nothing but proves visibility is still valuable.

**Visual:** the interactive "Beacon or browsing?" plots time gaps for a real user browsing and for a beacon; a jitter slider shows how 20% jitter still forms a tight cluster.

## Watch it done

Wanjiru stacks scheduled-task actions: thousands of GoogleUpdate and OneDrive tasks, a few KFL Inventory, and two odd ones, each on one host: `ParcelLabelPrinter` on LOS-OPS-07 and `OneDriveSyncCheck` on NBO-OPS-02, both running rundll32 on a DLL in `AppData\Roaming\Microsoft`. The real OneDrive task runs an .exe from `AppData\Local`. Beacon analysis shows NBO-OPS-02 posting to `status-relay.test` about every 300 seconds: a domain not in the report. New infrastructure, same behaviour.

## Lab

1. Write your hypothesis at the top of `SOC/S5/m4/hunt-notes.md`.
2. Stack scheduled-task creations and rundll32 command lines in `SOC/S5/fleet/sysmon-process.jsonl`; identify the outliers.
3. Run beacon analysis on `proxy.jsonl`; record the interval (in seconds) and jitter for each beacon you find.
4. Write `SOC/S5/m4/hunt-findings.csv` (`host,evidence,technique`) and `SOC/S5/m4/new-indicators.csv` (`type,value,evidence`).
5. Run `lil-check soc-s5-m4`.

## Your variation

Write one more hypothesis about GRAIN TIDE that this dataset cannot test, and name the data you would need.

## Check

Answer the questions in this Mission's check.

## Workplace note

Hunting is how senior analysts find what tools miss. Employers look for hunters who write clear hypotheses, show their queries and report "not found" honestly.
