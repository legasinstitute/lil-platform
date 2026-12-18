---
id: m4-building-the-timeline
lang: en
title: "Building the incident timeline"
minutes: 210
outcomes:
  - "Combine evidence from several sources into one ordered timeline."
  - "Normalise every source's clock to UTC and detect clock and time-zone differences."
  - "Tag key events with ATT&CK techniques and their source."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** One timeline, one clock

Legal, the insurer and the auditors will all ask the same question: what happened, in what order, and how do we know? Build the timeline from every source we have. Careful: not every system logs in UTC.

## Concept

A **timeline** is the backbone of an incident: every important event, in order, with its time, host, source and evidence. Analysts build it by merging sources, often called a **super timeline**.

**Clocks lie in three ways**

1. **Time zones**: one source writes local time without a zone. Lagos is UTC+1 all year; Freetown and Accra are UTC+0; Nairobi is UTC+3. A local time with no zone must be converted before merging.
2. **Formats**: ISO 8601 with Z, Unix epoch seconds (Zeek `ts`), Windows FILETIME, "10/08/2027" (which is the day?). Convert everything to `YYYY-MM-DD HH:MM:SS` UTC.
3. **Clock drift**: a machine's clock can be minutes off. Find an event seen by two sources (the same connection in Zeek and in the firewall) and compare.

**Method**

1. List the sources and each one's clock (README.txt is your friend; verify it).
2. Extract candidate events from each source with a query (DuckDB or Python), converting time to UTC as you go.
3. Merge, sort, then **cut**: keep key events, summarise repeats ("23 MFA prompts 02:11 to 02:24").
4. For each row: UTC time, host, source, what happened, ATT&CK technique.
5. Check the story reads in order. An effect before its cause means a clock problem.

```sql
-- DuckDB: Lagos firewall local time to UTC
SELECT local_time::TIMESTAMP - INTERVAL 1 HOUR AS utc_time, src, dst, bytes_out
FROM read_csv_auto('SOC/S4/incident/fw-lagos.csv') WHERE dst = '203.0.113.140' ORDER BY 1 LIMIT 5;
-- Zeek epoch to UTC
SELECT to_timestamp(ts) AT TIME ZONE 'UTC' AS utc_time, "id.orig_h", "id.resp_h", orig_bytes
FROM read_json_auto('SOC/S4/incident/zeek-conn.jsonl') WHERE "id.resp_h" = '203.0.113.140' ORDER BY ts LIMIT 5;
```

**Visual:** the interactive "Six clocks" lines up the six sources on one axis; a toggle shows the firewall rows an hour late before conversion and in place after.

## Watch it done

Wanjiru loads the firewall export and sees the first upload to 203.0.113.140 at 04:02, an hour after rclone started on FNA-FS01 at 03:02. The Zeek sensor shows the same connection at 03:02:14 UTC. The firewall is in Lagos and writes local time: she subtracts one hour, and the two sources agree. She writes the rule down in the timeline notes so nobody "fixes" it back.

## Lab

1. Build `SOC/S4/m4/timeline.csv` with columns `utc_time,host,source,event,attack` from all six sources in `SOC/S4/incident/`.
2. Include every key event from first MFA prompt to VPN session end; summarise repeated events in one row.
3. Convert every time to UTC; note each source's clock in `SOC/S4/m4/clock-notes.md`.
4. Tag key rows with ATT&CK technique IDs.
5. Run `lil-check soc-s4-m4`.

## Your variation

The EDR console exports in UTC but its server's clock was found to be 47 seconds fast. How would you prove that from the data you have, and how do you show the correction in the timeline?

## Check

Answer the questions in this Mission's check.

## Workplace note

A clean, sourced, UTC timeline is the piece of incident work most often reused by others: legal, insurers, auditors and the post-incident review. Learn to build one you would be happy to defend.
