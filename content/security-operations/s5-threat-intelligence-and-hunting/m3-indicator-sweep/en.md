---
id: m3-indicator-sweep
lang: en
title: "Indicator sweep"
minutes: 180
outcomes:
  - "Sweep 30 days of proxy and DNS logs for indicators."
  - "Assess each hit: compromise, blocked attempt, or benign."
  - "Record absence of hits as a result."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Have we already been hit?

Before hunting, answer the obvious question: did any KFL machine talk to GRAIN TIDE's infrastructure in the last 30 days? For each hit tell me what it means. A hit is not a compromise until you have looked.

## Concept

A **sweep** (retro-hunt) searches past telemetry for known indicators. Steps:

1. Normalise indicators (lowercase domains, no trailing dot; hashes lowercase).
2. Search every relevant source: DNS (queries), proxy (domains, IPs), firewall, EDR (hashes).
3. For each hit: first and last seen, count, hosts, and **context**: was the request allowed or blocked? What came back? What happened on the host afterwards?
4. **Assess**: compromised, attempted (blocked), or benign (for example a shared-hosting IP serving other sites).
5. Record indicators with **no hits**: that is evidence too, and it has a date.

```sql
-- DuckDB: hits for domain indicators
WITH ioc(v) AS (VALUES ('parcel-status.example'), ('cdn-update.test'), ('kfl-portal-login.example'))
SELECT p.domain, p.host, min(p.time) first_seen, max(p.time) last_seen, count(*) n, string_agg(DISTINCT p.action, ',') actions
FROM read_json_auto('SOC/S5/fleet/proxy.jsonl') p JOIN ioc ON p.domain = ioc.v GROUP BY ALL ORDER BY first_seen;
```

**Shared infrastructure**: an IP that hosts many sites will appear in normal traffic. Look at the **domain** requested: if it is an ordinary site, the hit is benign. This is why the report gave it low confidence.

**Visual:** the chart "30 days of GRAIN TIDE hits" plots each indicator hit per host per day; the shared-hosting IP lights up everywhere, the real hits are two short lines and one long one.

## Watch it done

Wanjiru's query returns `parcel-status.example` from LOS-OPS-07 on 12 September, allowed, followed by a request for `label.dll`, and then thousands of POSTs every few minutes for the rest of the month: compromised. `cdn-update.test` from ACC-FIN-03 on 19 September: one request, blocked by the proxy (403): attempted, blocked. 192.0.2.150 appears from many hosts, all for ordinary shopping and news sites: benign shared hosting. `kfl-portal-login.example`: no hits.

## Lab

1. Sweep all seven indicators across `SOC/S5/fleet/proxy.jsonl` and `dns.jsonl`.
2. Write `SOC/S5/m3/sweep.csv` (`ioc,host,first_seen_utc,last_seen_utc,count,assessment`). For the shared-hosting IP you may summarise in a few rows.
3. Write `SOC/S5/m3/notes.md`: indicators with no hits, the date range searched, and the hash (which source would you need to search it?).
4. Run `lil-check soc-s5-m3`.

## Your variation

LOS-OPS-07 is compromised. What do you do in the next 30 minutes, using what you learned in S4?

## Check

Answer the questions in this Mission's check.

## Workplace note

Sweeps are routine SOC work after every important report. The skill is in the assessment: saying "compromised", "blocked" or "benign" with evidence, quickly, and never confusing a hit with a compromise.
