---
id: m3-spotting-beaconing
lang: en
title: "Spotting beaconing"
minutes: 180
outcomes:
  - "Explain command-and-control beaconing and how jitter hides it."
  - "Measure connection intervals and regularity per host and destination."
  - "Rank candidate beacons and rule out legitimate periodic traffic."
  - "Combine timing with context (process, domain age, how many hosts) to turn a lead into a finding."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Is NBO-HR-03 phoning home?

`NBO-HR-03` connects to the same address roughly every minute, all night. So do dozens of harmless apps — update checkers, chat clients, sync tools. Do not just tell me HR-03 looks regular. Build a method that ranks *every* host-to-destination pair by how machine-like its timing is, run it across the week, and tell me where HR-03 lands.

## Before you begin

The lab uses the same Zeek `conn.log` from Mission 1. You compute intervals and statistics in DuckDB and Python (both from Module S1), and plot with matplotlib.

```console
$ duckdb -c "SELECT count(DISTINCT \"id.orig_h\"||'>'||\"id.resp_h\") AS pairs FROM read_json_auto('SOC/S2/zeek/conn.log')"
┌───────┐
│ pairs │
│ 21847 │
└───────┘
```

The one idea to hold: **a human clicks irregularly; a program obeys a clock — and that difference is measurable.** Malware that has taken a foothold usually *beacons*: it contacts its controller on a schedule to collect orders. The schedule is the tell, so you measure the regularity of the gaps between connections, score every pair, and rank. The catch is that plenty of legitimate software is also regular, and attackers add *jitter* to blur the schedule — so the score is only a lead. The finding comes when you pair a high score with context the attacker cannot easily fake: an unknown process, a days-old look-alike domain, and the fact that only one host in the whole office shows the pattern.

## Concept

Malware on a machine typically **beacons**: it reaches its **command-and-control (C2)** server on a regular schedule to ask for instructions and hand back results. Beacons tend to be small, regular and persistent. To evade simple detection, attackers add **jitter** — random variation in the interval, say ±10% — so the timing is not perfectly even.

### Measuring regularity per (source, destination) pair

1. Sort the connection start times and compute the **intervals** between consecutive connections.
2. Summarise the intervals' spread. The **coefficient of variation** — standard deviation ÷ mean — is the workhorse: low CV means a regular, machine-like cadence. (The **median absolute deviation** is a robust alternative that resists a few outliers.)
3. Look also at **size regularity** (similar bytes each time), **duration**, the **number of connections** (you need enough to judge — say 50+), and **time coverage** (all night, every night).
4. Combine these into a score and rank all pairs.

```python
import statistics as st
iv = [b - a for a, b in zip(times, times[1:])]   # intervals between sorted times
cv_interval = st.pstdev(iv) / st.mean(iv)        # lower = more regular
```

In DuckDB the intervals come from a window function:

```sql
SELECT src, dst,
       count(*) AS n,
       median(gap) AS median_s,
       stddev_pop(gap) / avg(gap) AS cv
FROM (
  SELECT "id.orig_h" AS src, "id.resp_h" AS dst,
         ts - lag(ts) OVER (PARTITION BY "id.orig_h", "id.resp_h" ORDER BY ts) AS gap
  FROM read_json_auto('SOC/S2/zeek/conn.log'))
WHERE gap IS NOT NULL
GROUP BY src, dst HAVING n >= 50 ORDER BY cv ASC;
```

### Ruling out legitimate periodic traffic

OS and antivirus updates, NTP, chat and email clients, monitoring agents and cloud sync are all regular. Rule them out with: an **allowlist** of known services; the **process** that made the connection (from EDR/Sysmon); the **domain's age and reputation**; and **how many hosts** show the same pattern — one host beaconing to an odd address is far more suspicious than all hosts contacting the same update server.

**Interactive:** The beacon-timing chart. A person clicks when they feel like it; a program checks the clock. Measure the gaps and the two pull apart.

## Watch it done

Wanjiru computes intervals per pair across 7 days with the window query above, then median, mean, standard deviation, count and nights-active. The three lowest-CV pairs with 200+ connections:

| Pair | Median | CV | Hosts sharing | Verdict |
|---|---|---|---|---|
| → Windows Update | 3600 s | 0.02 | all | allowlisted, every host — benign |
| → monitoring agent | 300 s | 0.03 | all servers | allowlisted — benign |
| NBO-HR-03 → 198.51.100.199:443 | 60.2 s | 0.05 | **1** | **C2 beacon** |

The window query behind that table returns one row per pair, and the beacon's near-zero CV is unmistakable beside the chatter of normal traffic:

```text
src          dst                  n    median_s   cv
NBO-HR-03    198.51.100.199:443   1436   60.2      0.05   <- metronome
(various)    time.windows.com      168  3600.0     0.02   <- NTP (all hosts, benign)
NBO-WS-11    cdn.example           240    14.7      1.31   <- a person browsing
```

The first two are regular *and* explained — every machine talks to Windows Update. The third is regular, on one host only, with similar byte sizes, active every night since day 2, and its SNI is a newly registered look-alike domain. "Timing got me the shortlist," she says; "the single host, the domain age and the size regularity got me the verdict."

## Lab

Use the S2 Zeek data.

1. For every (internal source, external destination) pair with **50+ connections**, compute: count, median interval, CV of intervals, CV of bytes, and active days.
2. Define a **beacon score** combining these and **document the formula** and why each term is in it.
3. Review your **top 10**: for each, decide beacon / legitimate / unsure with reasons (allowlist, how many hosts share it, SNI from ssl.log, domain age from `SOC/S2/zeek/domain-ages.csv`).
4. Plot the **interval histogram** for your top candidate and for one legitimate service, so the difference is visible:

```python
import matplotlib.pyplot as plt
plt.hist(intervals_beacon, bins=40); plt.title("NBO-HR-03 -> 198.51.100.199")
plt.xlabel("interval (s)"); plt.ylabel("count"); plt.savefig("SOC/S2/m3/beacon_hist.png")
```

The histogram makes the difference visible at a glance — a beacon is a single tall spike at its interval, a human is a broad smear:

```text
beacon  NBO-HR-03 -> 198.51.100.199     human  NBO-WS-11 -> cdn.example
 58-62s |##############################    0-60s |########
 52-58s |#                                60-600s|#####
 62-68s |#                               600s+   |###
```

5. Save code and results in `SOC/S2/m3/`. Run `lil-check soc-s2-m3`.

**Try it yourself:** take the intervals `[60, 61, 59, 60, 62, 58]` (a tight beacon) and `[5, 900, 12, 3600, 40, 1]` (a human). Compute the CV of each by hand or in Python and confirm the beacon's is far smaller. Then add ±50% jitter to the first list in your head — does the CV stay *low enough* to still rank above the human's?

## Common mistakes

- Judging a pair on too few connections. With 5 points the statistics are noise; require enough (50+) before you trust a CV.
- Calling every low-CV pair a beacon. Windows Update is the lowest-CV thing in most networks — regularity plus *no innocent explanation* is the signal, not regularity alone.
- Using mean interval without a spread measure. Two pairs can share a 60-second mean while one is a metronome and the other is scattered; the CV is what separates them.
- Ignoring "how many hosts". A pattern on one host is suspicious; the same pattern on every host is an enterprise service — the host count is one of your strongest discriminators.
- Forgetting jitter when you design the score. A score that only rewards near-zero CV will miss a deliberately jittered beacon; weight persistence and single-host rarity too.

## Go deeper

Beacon detection is a standard network-hunting technique — the open-source tool RITA and many commercial NDR products implement versions of exactly this interval-and-regularity analysis. The reason it generalises is that the attacker faces a genuine trade-off: the more jitter and the longer the sleep they add to hide the schedule, the slower and less responsive their control channel becomes, so real C2 frameworks cluster in a band that is irregular enough to dodge naive detection but regular enough to be usable — and that band is what your score is tuned to catch.

This is why the verdict never rests on timing alone. The durable signals an attacker cannot cheaply fake are persistence over many nights, size regularity (a beacon's check-in payloads are similar), single-host rarity, and a young or look-alike domain. Combine those with the process context you will get from EDR/Sysmon (Module S1's m2) and a timing lead becomes a defensible finding.

**Think it through:** your top-scoring pair is a host contacting `time.windows.com` every 3600 seconds with a CV of 0.01 — more regular than the HR-03 beacon. Why is it *not* your finding? *(Because regularity is explained: it is NTP/Windows time sync, it is allowlisted, it runs on every host, and the domain is old and Microsoft-owned. The score correctly ranks it as machine-like; the context correctly clears it. A score without context would cry wolf on the most regular — and most benign — traffic in the network.)*

## Check yourself

1. What is beaconing, and why does an attacker add jitter?
2. Which single statistic best captures how regular a pair's intervals are, and which direction means "more regular"?
3. Why is a low CV on its own not enough to declare a beacon?
4. Why is "how many hosts share the pattern" such a useful discriminator?
5. An attacker raises jitter to ±50% and sleeps during office hours. Which of your measures weaken, and what would you lean on instead?

**Answers.**
1. Malware contacting its C2 server on a schedule for instructions; jitter (random interval variation) is added to make the schedule look less regular and evade simple timing detection.
2. The coefficient of variation (stddev ÷ mean) of the intervals; lower means more regular.
3. Because plenty of legitimate software is highly regular (updates, NTP, monitoring); regularity needs to be paired with the absence of an innocent explanation.
4. Because an enterprise service shows the same pattern on many/all hosts, while a compromise usually shows on one — so a one-host regular pattern is far more suspicious than an all-host one.
5. CV weakens (the intervals scatter) and office-hours sleep dents time-coverage; lean on long-run persistence, size regularity, single-host rarity, young/look-alike domain, and process context, and add per-night counts.

## Your variation

The attacker changes jitter to ±50% and sleeps during office hours. In four sentences, say which of your measures still work, which fail, and one new measure you would add — and why it resists this evasion.

## Workplace note

Beacon hunting is a bread-and-butter skill in network defence, and the discipline it teaches — a reproducible score that produces *leads*, combined with context that produces *verdicts* — is exactly how a mature SOC avoids both missing real C2 and drowning in false alarms. An analyst who can show the formula, defend each term, and then explain why the most regular traffic in the network is the benign one is demonstrating professional-grade judgement.
