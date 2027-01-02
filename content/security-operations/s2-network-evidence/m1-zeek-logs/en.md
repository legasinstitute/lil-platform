---
id: m1-zeek-logs
lang: en
title: "Zeek connection, DNS and HTTP logs"
minutes: 180
outcomes:
  - "Read Zeek conn.log, dns.log and http.log and link them by uid."
  - "Summarise who talked to whom, how much and for how long, with zeek-cut, DuckDB or Python."
  - "Find unusual connections: rare destinations, large transfers, odd ports and long connections."
  - "Explain why network logs survive an attacker who deletes endpoint logs."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Nairobi's Zeek sensor

The Nairobi office has a Zeek sensor watching the internet link. Here is why that matters: an attacker who gets onto a laptop can delete that laptop's logs, but they cannot reach into a passive network sensor and erase what it already wrote. This week you learn to read those logs. Start with a simple question — in the last 24 hours, which internal machines talked to destinations that nobody else in the office talks to?

## Before you begin

The lab gives you a week of Zeek logs from the Nairobi sensor as JSON. You query them with DuckDB (from Module S1) or with Zeek's own `zeek-cut`. No packet capture yet — that is Mission 2.

```console
$ ls SOC/S2/zeek/
conn.log  dns.log  http.log  ssl.log  x509.log  hosts.csv  allowlist.csv  domain-ages.csv
$ duckdb -c "SELECT count(*) FROM read_json_auto('SOC/S2/zeek/conn.log')"
┌──────────┐
│ count(*) │
│  410213  │
└──────────┘
```

The one idea to hold: **Zeek does not record what was said on the network, it records who spoke to whom, when, for how long, and how much** — one line per connection, whether or not the traffic was encrypted. That metadata is enough to catch the two things endpoint logs most often miss: a machine quietly phoning out to a command-and-control server, and data being carried off the network. And because the sensor sits in the network path rather than on the endpoint, its record is the one an attacker on a compromised laptop cannot quietly delete. Learning to read conn.log, dns.log and http.log, and to stitch them together by the connection's `uid`, is the foundation of every network investigation in this path.

## Concept

**Zeek** (formerly Bro) watches network traffic and writes **structured logs** about it rather than saving full packets. One connection becomes one line in `conn.log`; protocol details go to `dns.log`, `http.log`, `ssl.log`, `files.log` and others, all linked to the connection by its **uid**.

### conn.log — the spine

| Field | Meaning |
|---|---|
| ts | start time (Unix epoch seconds) |
| uid | connection ID — links to every other log |
| id.orig_h / id.orig_p | client (originator) IP / port |
| id.resp_h / id.resp_p | server (responder) IP / port |
| proto / service | tcp/udp / detected protocol (dns, http, ssl…) |
| duration | seconds the connection lasted |
| orig_bytes / resp_bytes | payload bytes sent / received |
| conn_state | how it ended |

The `conn_state` values you will use most:

| State | Meaning |
|---|---|
| SF | normal establishment and close |
| S0 | connection attempt, no reply seen |
| REJ | connection rejected |
| RSTO / RSTR | reset by originator / responder |

### The protocol logs

`dns.log`: `query`, `qtype_name` (A, AAAA, TXT, MX…), `rcode_name` (NOERROR, NXDOMAIN), `answers`. `http.log`: `host`, `uri`, `method`, `status_code`, `user_agent`, `request_body_len`, `response_body_len`. Each line carries the same `uid` as its connection in conn.log, which is how you answer "that big upload — what domain was it to, and over what protocol?"

### Reading the logs

`zeek-cut` pulls named columns from a TSV Zeek log:

```bash
cat conn.log | zeek-cut ts id.orig_h id.resp_h id.resp_p service duration orig_bytes resp_bytes | head
```

DuckDB reads the JSON form and lets you aggregate (note the quoted dotted field names):

```sql
SELECT "id.orig_h" AS src, "id.resp_h" AS dst, "id.resp_p" AS port,
       count(*) AS n, sum(orig_bytes) AS up, sum(resp_bytes) AS down
FROM read_json_auto('SOC/S2/zeek/conn.log')
GROUP BY ALL ORDER BY up DESC LIMIT 20;
```

Run against a week of Nairobi traffic, that aggregation ranks who sent the most out — and the exfiltration sits right at the top, far above normal browsing:

```text
src           dst               up (bytes)
10.20.5.33    198.51.100.199     4,048,000   <- one host, one external IP, 4 MB up
10.20.5.1     93.184.216.34         12,500
10.20.5.4     93.184.216.34         12,500
```

Normal hosts send kilobytes up and receive megabytes down (that is what browsing looks like); a host sending *megabytes up* to a single external address is the shape of data leaving.

### What Zeek answers well

Rare destinations (a server only one host ever contacts); large uploads (`orig_bytes` far bigger than `resp_bytes`); long-lived connections; connections on unusual ports; floods of failed connections (`S0`/`REJ` — scanning); DNS for newly seen domains; HTTP with odd user-agents. Encrypted traffic (HTTPS) hides the content, but Zeek still records who, when, how much, and the TLS metadata you will use in Mission 5.

**Interactive:** One flow, four logs. Zeek stands at the Nairobi exit and keeps a diary — not what was said, but who spoke with whom, when, and how much — and every entry shares one `uid`.

## Watch it done

Wanjiru loads 24 hours of Nairobi Zeek JSON into DuckDB — 410,000 connections — and asks her rare-destination question: destinations contacted by exactly one internal host, with the big CDNs excluded.

```sql
WITH ext AS (
  SELECT "id.resp_h" AS dst, count(DISTINCT "id.orig_h") AS hosts,
         count(*) AS conns, sum(orig_bytes) AS up
  FROM read_json_auto('SOC/S2/zeek/conn.log')
  WHERE "id.resp_h" NOT LIKE '10.%'              -- external only
  GROUP BY dst)
SELECT * FROM ext
WHERE hosts = 1 AND dst NOT IN (SELECT addr FROM read_csv_auto('SOC/S2/zeek/allowlist.csv'))
ORDER BY conns DESC LIMIT 20;
```

Following that destination's `uid` into the other logs names it without any guesswork:

```sql
SELECT c.uid, c."id.orig_h" AS src, s.server_name AS sni, x.certificate_subject AS cert
FROM read_json_auto('SOC/S2/zeek/conn.log') c
LEFT JOIN read_json_auto('SOC/S2/zeek/ssl.log') s ON c.uid = s.uid
LEFT JOIN read_json_auto('SOC/S2/zeek/x509.log') x ON s.cert_chain_fuids[1] = x.id
WHERE c."id.resp_h" = '198.51.100.199';
-- the SNI and a just-issued look-alike certificate turn an IP into a story
```

Thirty-seven destinations come back. One stands out: `NBO-HR-03` made 1,436 connections to `198.51.100.199:443`, roughly one a minute, each small and about the same size, all night. She notes it — "possible beacon, carry into Mission 3" — and moves on. She has not proved anything yet; she has found the thread to pull.

## Lab

The kit provides `SOC/S2/zeek/` — 7 days of Nairobi Zeek logs (conn, dns, http, ssl, x509) as JSON, about 250,000 lines, plus `hosts.csv` (IP → host name), `allowlist.csv` and `domain-ages.csv`.

1. **Network summary**: top 10 talkers by bytes out, top 10 destination ports, and a count of each `conn_state`.
2. **Rare destinations**: external destinations contacted by only one internal host on any day, excluding anything in `allowlist.csv`.
3. **Three largest uploads** to the internet — and for each, follow its `uid` into dns.log/http.log/ssl.log to name the domain and protocol:

```sql
SELECT c.uid, c."id.orig_h" src, c."id.resp_h" dst, c.orig_bytes up, d.query AS dns_name
FROM read_json_auto('SOC/S2/zeek/conn.log') c
LEFT JOIN read_json_auto('SOC/S2/zeek/dns.log') d ON c.uid = d.uid
ORDER BY c.orig_bytes DESC LIMIT 3;
```

4. **Scanning hosts**: internal hosts with more than 500 `S0` or `REJ` connections in any one hour.
5. Save queries in `SOC/S2/m1/answers.sql` and notes in `notes.md`.
6. Run `lil-check soc-s2-m1`.

**Try it yourself:** run the rare-destinations query once *with* the `allowlist.csv` exclusion and once without. Count the rows each way and explain, in one line, why the allowlist is doing most of the work of turning 200+ "rare" destinations into a shortlist a human can actually review.

## Common mistakes

- Forgetting to quote dotted field names in DuckDB — `id.orig_h` unquoted is read as a struct path and errors or returns null.
- Treating every rare destination as suspicious. New software, a staff member's travel, and small cloud services all produce rare destinations; rare is a filter, not a verdict.
- Ignoring direction. `orig_bytes` vs `resp_bytes` is the difference between an upload (possible exfiltration) and a download (usually normal) — reading the wrong one inverts the finding.
- Analysing conn.log alone. The `uid` join to dns/http/ssl is what turns "a lot of bytes to an IP" into "a lot of bytes to `updates.cloudsync-cdn.example` over TLS" — which you can actually judge.
- Counting `S0` across the whole week and calling it scanning. Scanning is a *burst*; bucket by hour or you will flag normal retry noise.

## Go deeper

Zeek's logs are the native format of a great deal of the network-detection industry: many commercial NDR (network detection and response) products either run Zeek under the hood or ingest its logs, so the fields you are learning here transfer directly to tools you will meet in a SOC job. The same is true of `zeek-cut` versus DuckDB — `zeek-cut` is perfect for a quick look at one TSV log on a sensor, while DuckDB's SQL is what you reach for when you need to join logs and aggregate over a week, which is most real work.

One subtlety worth internalising now: Zeek records *payload* bytes in `orig_bytes`/`resp_bytes`, not bytes-on-the-wire, and for some UDP and short-lived flows those can be zero even though the connection happened. When you estimate how much data left the network (which you will do for real in Mission 4), say which field you used and why, because the honest answer to "how much did they take?" depends on it.

**Think it through:** your top-uploads query returns a connection with `orig_bytes` of 4 MB to an external IP, but the `uid` join to dns.log returns null — there is no DNS record for it. Give two innocent explanations and one that should worry you. *(Innocent: the host used a cached DNS answer from earlier so no query appears in this window, or it connected to a hard-coded IP for a legitimate reason like an NTP or monitoring endpoint. Worrying: malware configured with a raw IP address precisely so it never makes a DNS query — which is itself a weak signal worth carrying forward.)*

## Check yourself

1. Which field links conn.log to dns.log and http.log?
2. What does `conn_state` S0 mean, and what does a burst of them from one host suggest?
3. `orig_bytes` much larger than `resp_bytes` suggests what, and why does direction matter?
4. Why can Zeek still be useful on fully encrypted HTTPS traffic?
5. Why is a passive network sensor's log often more trustworthy after a compromise than the endpoint's own log?

**Answers.**
1. The `uid` — every connection has a unique one, carried into each protocol log.
2. A connection attempt with no reply seen; a burst from one host suggests scanning or traffic being blocked.
3. An upload from the internal host (possible exfiltration); direction matters because the same byte count downloaded is usually normal, so reading the wrong field inverts the finding.
4. It still records who connected to whom, when, for how long, how much data moved, and the TLS metadata (SNI, certificate) — enough to spot beacons and large transfers without seeing content.
5. Because an attacker who controls the endpoint can delete or tamper with its logs, but cannot reach a passive sensor in the network path, so the sensor's record of the connection survives.

## Your variation

Explain, in four sentences, why "rare destination" on its own produces many false positives in a real office, and give two concrete ways to cut them down (name the data each way needs).

## Workplace note

Network security monitoring — Zeek, Suricata, NetFlow — is a standard SOC data source, valued precisely because it catches command-and-control and data theft that endpoint logs miss or that an attacker has erased. Because Zeek's log schema is reused across the NDR industry, an analyst fluent in conn/dns/http/ssl and the `uid` join can sit down in front of an unfamiliar commercial tool and already know what the data means.
