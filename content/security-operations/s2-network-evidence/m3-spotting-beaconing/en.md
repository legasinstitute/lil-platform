---
id: m3-spotting-beaconing
lang: en
title: "Spotting beaconing"
minutes: 180
outcomes:
  - "Explain command-and-control beaconing and how jitter hides it."
  - "Measure connection intervals and regularity per host and destination."
  - "Rank candidate beacons and rule out legitimate periodic traffic."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Is NBO-HR-03 phoning home?

`NBO-HR-03` connects to the same address roughly every minute, all night. So do dozens of legitimate apps (update checkers, chat clients, sync tools). Build a method that ranks every host-destination pair by how "machine-like" its timing is, and tell me whether HR-03 is the worst.

## Concept

Malware that has infected a machine usually **beacons**: it contacts its **command-and-control (C2)** server on a schedule to ask for instructions. Beacons are often small, regular and persistent. Attackers add **jitter** (random variation, for example ±10%) to look less regular.

**Measuring regularity** for each (source, destination) pair:

1. Sort connection start times; compute the **intervals** between consecutive connections.
2. Compute the **median interval** and a measure of spread: the **coefficient of variation** (standard deviation ÷ mean) or the **median absolute deviation**. Low spread = regular.
3. Also look at **size regularity** (similar bytes each time), **duration**, **number of connections** (enough to judge, for example 50+), and **time coverage** (all night, every night).
4. Combine into a score and rank.

```python
import statistics as st
iv = [b - a for a, b in zip(times, times[1:])]
cv = st.pstdev(iv) / st.mean(iv)          # lower = more regular
```

**Legitimate periodic traffic**: OS and antivirus updates, NTP, chat and email clients, monitoring agents, cloud sync. Rule them out with an allowlist of known services, the process (from EDR/Sysmon), the domain's age and reputation, and whether many hosts show the same pattern (one host is more suspicious than all hosts).

**Visual:** the linked view "Beacon timing chart" plots connection times for a destination as dots on a timeline and as a histogram of intervals; switch between the HR laptop, Teams, and Windows Update and see their shapes.

## Watch it done

Wanjiru computes intervals per pair across 7 days with DuckDB (`lag(ts) OVER (PARTITION BY src, dst ORDER BY ts)`), then median, mean, standard deviation, count and nights active. Top three by lowest CV with 200+ connections: Windows Update agent (allowlisted, all hosts), the monitoring agent (allowlisted, all servers), and `NBO-HR-03 → 198.51.100.199:443`: median 60.2 s, CV 0.05, similar bytes, every night since day 2, SNI a newly registered look-alike domain. Only one host. Verdict: high-confidence C2 beacon.

## Lab

1. Using the S2 Zeek data, compute for every internal source and external destination pair with 50+ connections: count, median interval, CV of intervals, CV of bytes, active days.
2. Rank pairs by a beacon score you define and justify (document the formula).
3. Review the top 10: for each, decide beacon / legitimate / unsure with reasons (allowlist, how many hosts share it, SNI, domain age from `SOC/S2/zeek/domain-ages.csv`).
4. Plot the interval histogram for your top candidate and one legitimate service (matplotlib, installed in your setup).
5. Save code and results in `SOC/S2/m3/`. Run `lil-check soc-s2-m3`.

## Your variation

The attacker changes jitter to ±50% and sleeps during office hours. Which of your measures still work, and what would you add?

## Check

Answer the questions in this Mission's check.

## Workplace note

Beacon detection is a standard network hunting technique (RITA and many NDR products implement versions of it). Scores are leads, not verdicts: combining timing with process, domain and host context is what turns a lead into a finding.
