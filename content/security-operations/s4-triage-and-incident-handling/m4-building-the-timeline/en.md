---
id: m4-building-the-timeline
lang: en
title: "Building the incident timeline"
minutes: 210
outcomes:
  - "Combine evidence from several sources into one ordered timeline."
  - "Normalise every source's clock to UTC and detect clock and time-zone differences."
  - "Tag key events with ATT&CK techniques and their source."
  - "Prove a clock is wrong from an event two sources both recorded."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** One timeline, one clock

Legal, the insurer and the auditors will all ask the same question: what happened, in what order, and how do we know? Build the timeline from every source we have. Be careful — not every system logs in UTC, and a timeline where the upload appears to finish before it started will be torn apart in review.

## Before you begin

The lab gives you six sources from the Freetown incident, each with its own clock and format. You extract, convert and merge them with DuckDB or Python into one timeline CSV.

```console
$ ls SOC/S4/incident/
win-sec.jsonl  sysmon.jsonl  vpn.csv  zeek-conn.jsonl  fw-lagos.csv  edr.jsonl  README.txt
```

The one idea to hold: **a timeline is the backbone of an incident, and its credibility rests entirely on getting every clock onto one honest UTC axis.** You merge events from many sources into one ordered list — a "super timeline" — but sources lie about time in three ways: they use different *time zones* (often local time with no zone marked), different *formats* (ISO 8601, Unix epoch, Windows FILETIME, ambiguous `10/08/2027`), and their clocks *drift*. The fix is method, not guesswork: record each source's clock, convert everything to UTC as you extract it, and prove any suspected drift against an event two sources both recorded. A timeline where an effect precedes its cause is not a mystery — it is a clock error you must find before anyone else does.

## Concept

A **timeline** lists every important event in order, each with its time, host, source and evidence. Analysts build it by merging sources — a **super timeline**.

### Clocks lie in three ways

1. **Time zones.** One source writes local time with no zone. Lagos is UTC+1 all year; Freetown and Accra are UTC+0; Nairobi is UTC+3. A local time with no zone must be converted before merging.
2. **Formats.** ISO 8601 with `Z`; Unix epoch seconds (Zeek `ts`); Windows FILETIME; `10/08/2027` (which is the day?). Convert everything to `YYYY-MM-DD HH:MM:SS` UTC.
3. **Clock drift.** A machine's clock can be minutes off. Find an event seen by two sources (the same connection in Zeek and in the firewall) and compare to measure the offset.

### Method

1. List the sources and each one's clock (`README.txt` is your friend — but verify it).
2. Extract candidate events from each source, converting time to UTC as you go.
3. Merge, sort, then **cut**: keep key events, summarise repeats ("23 MFA prompts, 02:11–02:24").
4. For each row: UTC time, host, source, what happened, ATT&CK technique.
5. Check the story reads in order. An effect before its cause means a clock problem.

```sql
-- Lagos firewall writes LOCAL time (UTC+1): subtract an hour
SELECT local_time::TIMESTAMP - INTERVAL 1 HOUR AS utc_time, src, dst, bytes_out
FROM read_csv_auto('SOC/S4/incident/fw-lagos.csv')
WHERE dst = '203.0.113.140' ORDER BY 1 LIMIT 5;
-- Zeek logs epoch seconds: convert to a UTC timestamp
SELECT to_timestamp(ts) AT TIME ZONE 'UTC' AS utc_time, "id.orig_h", "id.resp_h", orig_bytes
FROM read_json_auto('SOC/S4/incident/zeek-conn.jsonl')
WHERE "id.resp_h" = '203.0.113.140' ORDER BY ts LIMIT 5;
```

**Interactive:** Six clocks. The files left at 03:02; the firewall says 04:02. Did it happen twice — or is one clock an hour out?

## Watch it done

Wanjiru loads the firewall export and sees the first upload to `203.0.113.140` at **04:02** — an hour *after* `rclone` started on FNA-FS01 at **03:02**. That ordering is impossible (the upload cannot precede the tool that made it by an hour and also be the same event). The Zeek sensor shows the same connection at **03:02:14 UTC**. The firewall is in Lagos and writes local time (UTC+1): she subtracts one hour and the two sources agree to the second. She writes the conversion rule down in the timeline notes — "fw-lagos.csv is UTC+1, subtract 1h" — so that nobody later "corrects" it back and re-breaks the timeline. The proof is the one connection both sources logged, side by side:

```text
source        raw time           normalised (UTC)
zeek-conn     ts=1800000134       03:02:14
fw-lagos      2027-06-06 04:02:14  -> 03:02:14   (UTC+1, -1h)   ✓ agree
```

The finished `timeline.csv` reads as one honest story on one clock:

```csv
utc_time,host,source,event,attack
2027-06-06T02:11:00Z,FNA-VPN,vpn,"first of 23 MFA prompts to m.kamara",T1621
2027-06-06T02:24:00Z,FNA-VPN,vpn,"MFA prompt approved; VPN session starts",T1078
2027-06-06T02:41:00Z,FNA-FIN-02,sysmon,"LSASS access (credential dump)",T1003.001
2027-06-06T03:02:14Z,FNA-FS01,zeek,"rclone upload to 203.0.113.140 begins",T1048
```

## Lab

1. Build `SOC/S4/m4/timeline.csv` with columns `utc_time,host,source,event,attack` from all six sources in `SOC/S4/incident/`.
2. Include every key event from the first MFA prompt to the VPN session end; summarise repeated events in one row.
3. Convert every time to UTC; note each source's clock in `SOC/S4/m4/clock-notes.md`.
4. Tag key rows with ATT&CK technique IDs.
5. Run `lil-check soc-s4-m4`.

**Try it yourself:** take the firewall's 04:02 event and the Zeek 03:02:14 event for the *same* connection to `203.0.113.140`. Show the arithmetic that proves the firewall is UTC+1 (not that the upload happened twice), and write the one-line note you would leave in `clock-notes.md` so the correction survives review.

## Common mistakes

- Merging local times without a zone. A Lagos event at "04:02" placed next to a UTC event at "03:02" reorders the whole story; convert before you merge, never after.
- Trusting `README.txt` without checking. The documented clock is a starting hypothesis; verify it against a two-source event, because a server's zone or drift can be wrong in the documentation too.
- Leaving an impossible order in the timeline. An effect before its cause is a clock bug, not a curiosity; find it, because a reviewer will, and an unexplained reversal discredits the whole document.
- Keeping every repeated event. 23 MFA prompts as 23 rows buries the story; summarise as one row ("23 prompts 02:11–02:24") and keep the detail in the source.
- Not recording the conversions. An undocumented "-1h" gets silently reverted by the next person; write every clock rule down so the correction is permanent.

## Go deeper

A clean, sourced, UTC timeline is the piece of incident work most often *reused* by others — legal, the insurer, the auditors and the post-incident review all build on it — which is why it must be defensible line by line, not merely plausible. The discipline of recording your clock conversions is part of that defensibility: when an auditor asks "why does the firewall say 04:02 but your timeline says 03:02?", the answer "fw-lagos.csv is UTC+1, here is the Zeek event that confirms it" is the difference between a timeline that survives scrutiny and one that gets thrown out.

Drift detection by cross-source comparison is a genuinely useful trick beyond time zones. Any time two independent sources record the same physical event — the same TCP connection in Zeek and in the firewall, the same logon in the DC log and the EDR — the gap between their timestamps *is* the combined clock offset, and you can use it to correct a source whose absolute clock you do not otherwise trust. That is how you handle the EDR server that is "in UTC" but 47 seconds fast: you do not take its word, you measure it against an event something else also saw.

**Think it through:** the EDR console exports in UTC, but you suspect its server clock is 47 seconds fast. How do you prove it, and how do you show the correction? *(Find an event the EDR and another source both recorded — e.g. the outbound connection to 203.0.113.140 that Zeek also logged. If the EDR's timestamp is consistently ~47 s ahead of Zeek's for that and other shared events, that is your measured offset. In the timeline you apply the −47 s correction to EDR rows and record it in clock-notes.md ("EDR server +47 s vs Zeek, confirmed on the 203.0.113.140 connection; EDR times adjusted −47 s"), so the correction is both applied and auditable.)*

## Check yourself

1. What three ways can source clocks mislead you when merging a timeline?
2. Why convert every timestamp to UTC before merging, not after?
3. The firewall shows an upload an hour after the tool that produced it started. What does that tell you?
4. How do you measure a suspected clock offset on a source?
5. Why must every clock conversion be written down?

**Answers.**
1. Time zones (local time with no zone marked), formats (epoch, FILETIME, ambiguous dates), and clock drift (a machine's clock minutes off).
2. Because merging local and UTC times together silently reorders events; converting first puts every event on one honest axis before they are sorted.
3. A clock error — almost certainly a time-zone offset (the firewall logging local time) — not two separate events; an effect cannot precede its cause.
4. Find an event two independent sources both recorded and compare their timestamps; the consistent gap is the offset to correct.
5. So the correction survives review and is not silently reverted by the next person, and so an auditor can see exactly why a source's raw time differs from the timeline.

## Your variation

The EDR console exports in UTC but its server's clock was found to be 47 seconds fast. In four sentences, explain how you would prove that from the data you have and how you would show the correction in the timeline so it is defensible.

## Workplace note

A clean, sourced, UTC timeline is the incident artifact most reused downstream — by legal, insurers, auditors and the post-incident review — so it must be defensible line by line. An analyst who records every clock, proves every correction against a shared event, and summarises without losing the order is producing the kind of timeline a world-class response would stake a regulatory filing on.
