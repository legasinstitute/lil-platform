---
id: m1-zeek-logs
lang: en
title: "Zeek connection, DNS and HTTP logs"
minutes: 180
outcomes:
  - "Read Zeek conn.log, dns.log and http.log and link them by uid."
  - "Summarise who talked to whom, how much and for how long, with zeek-cut, DuckDB or Python."
  - "Find unusual connections: rare destinations, large transfers, odd ports and long connections."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Nairobi's Zeek sensor

The Nairobi office has a Zeek sensor on the internet link. Endpoint logs can be deleted by an attacker; network logs from a sensor usually cannot. This week you learn to read them. Start with a simple question: in the last 24 hours, which internal machines talked to destinations nobody else in the office talks to?

## Concept

**Zeek** (formerly Bro) watches network traffic and writes **structured logs** about it, not full packets. One connection becomes one line in `conn.log`; protocol details go to `dns.log`, `http.log`, `ssl.log`, `files.log` and others, linked by the connection's **uid**.

**conn.log key fields**

| Field | Meaning |
|---|---|
| ts | start time (Unix epoch seconds) |
| uid | connection ID, links to other logs |
| id.orig_h / id.orig_p | client IP / port |
| id.resp_h / id.resp_p | server IP / port |
| proto / service | tcp, udp / detected protocol (dns, http, ssl...) |
| duration | seconds |
| orig_bytes / resp_bytes | payload bytes each way |
| conn_state | how it ended: SF normal, S0 no reply, REJ rejected, RSTO/RSTR resets |

**dns.log**: `query`, `qtype_name` (A, AAAA, TXT, MX...), `rcode_name` (NOERROR, NXDOMAIN), `answers`. **http.log**: `host`, `uri`, `method`, `status_code`, `user_agent`, `request_body_len`, `response_body_len`.

**Tools**

```bash
cat conn.log | zeek-cut ts id.orig_h id.resp_h id.resp_p service duration orig_bytes resp_bytes | head
```
```sql
-- DuckDB on Zeek JSON logs
SELECT "id.orig_h" src, "id.resp_h" dst, "id.resp_p" port, count(*) n, sum(orig_bytes) up, sum(resp_bytes) down
FROM read_json_auto('conn.log') GROUP BY ALL ORDER BY up DESC LIMIT 20;
```

**Questions Zeek answers well**: rare destinations (contacted by only one host), large uploads (`orig_bytes` much bigger than `resp_bytes`), long-lived connections, connections on unusual ports, many failed connections (`S0`, `REJ`: scanning), DNS for newly seen domains, HTTP with odd user agents.

**Encrypted traffic** (HTTPS) hides content, but Zeek still sees who, when, how much, and TLS metadata (Mission 5).

**Visual:** the 3D model "KFL Nairobi network with traffic flows" shows the sensor on the uplink and animated flows between laptops, servers and the internet; thickness is bytes, colour is protocol.

## Watch it done

Wanjiru loads 24 hours of Nairobi Zeek JSON into DuckDB: 410,000 connections. "Rare destinations": destinations contacted by exactly one internal host, excluding big CDNs. 37 results. One stands out: `NBO-HR-03` made 1,436 connections to `198.51.100.199:443`, every minute or so, small and similar sizes, all night. She adds it to the S2 investigation and moves to Mission 3 (beaconing).

## Lab

The kit provides `SOC/S2/zeek/` with 7 days of Nairobi Zeek logs (conn, dns, http, ssl, x509) in JSON, about 250,000 lines, plus `hosts.csv` mapping IPs to host names.

1. Produce the "network summary": top 10 talkers by bytes out, top 10 destination ports, connection states.
2. Find destinations contacted by only one internal host on any day (exclude destinations in `SOC/S2/zeek/allowlist.csv`).
3. Find the three largest uploads to the internet and link each to its DNS name and HTTP or TLS details via uid.
4. Find internal hosts with more than 500 `S0` or `REJ` connections in an hour (scanning).
5. Save queries in `SOC/S2/m1/answers.sql` and notes in `notes.md`.
6. Run `lil-check soc-s2-m1`.

## Your variation

Explain why "rare destination" alone produces many false positives, and two ways to reduce them.

## Check

Answer the questions in this Mission's check.

## Workplace note

Network security monitoring (Zeek, Suricata, NetFlow) is a standard SOC data source, especially for detecting command-and-control and data theft that endpoint logs miss. Zeek's log format is also used by many commercial NDR products, so these skills transfer directly.
