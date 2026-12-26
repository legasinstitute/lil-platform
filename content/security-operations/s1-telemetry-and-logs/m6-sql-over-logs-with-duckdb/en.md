---
id: m6-sql-over-logs-with-duckdb
lang: en
title: "SQL over logs with DuckDB"
minutes: 180
outcomes:
  - "Load JSON, CSV and Parquet logs into DuckDB and query them with SQL."
  - "Normalise fields from different sources into a common schema."
  - "Join sources on user, host, IP and time windows to follow an attacker across logs."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** One question, five log sources

Our SIEM licence is limited, so analysts often answer questions straight from exported logs. Learn DuckDB: it reads all our formats directly and is fast enough for millions of events on a laptop. Then answer: "Which accounts logged in from the attacker's IPs anywhere in KFL this month?"

## Concept

**DuckDB** is a free, embedded analytical database. It queries files directly with SQL, no server needed:

```sql
-- Windows events (JSON lines)
SELECT EventID, count(*) AS n FROM read_json_auto('lagos-dc.jsonl') GROUP BY EventID ORDER BY n DESC;
-- CloudTrail with nested fields
SELECT eventTime, eventName, userIdentity.userName AS user, sourceIPAddress
FROM read_json_auto('cloudtrail.jsonl') WHERE eventSource = 'iam.amazonaws.com';
-- CSV and Parquet
SELECT * FROM read_csv_auto('vpn.csv') LIMIT 5;
SELECT * FROM 'zeek_conn.parquet' WHERE "id.resp_p" = 443;
```

Run it as the `duckdb` command-line tool, or from Python (`pip install duckdb`, `duckdb.sql("...").df()`).

**Normalise** different sources into one shape, for example `ts, source, host, user, src_ip, action, outcome`, with views:

```sql
CREATE VIEW auth AS
SELECT TimeCreated::TIMESTAMP AS ts, 'windows' AS source, Computer AS host, TargetUserName AS user,
       IpAddress AS src_ip, CASE EventID WHEN 4624 THEN 'logon' WHEN 4625 THEN 'logon' END AS action,
       CASE EventID WHEN 4624 THEN 'success' ELSE 'failure' END AS outcome
FROM read_json_auto('lagos-dc.jsonl') WHERE EventID IN (4624, 4625)
UNION ALL
SELECT ts, 'linux', host, user, src_ip, 'ssh', outcome FROM read_csv_auto('ssh-parsed.csv')
UNION ALL
SELECT eventTime::TIMESTAMP, 'aws', 'aws', userIdentity.userName, sourceIPAddress, eventName,
       CASE WHEN errorCode IS NULL THEN 'success' ELSE 'failure' END
FROM read_json_auto('cloudtrail.jsonl');
```

**Time windows**: `date_trunc('minute', ts)`, `ts BETWEEN a AND a + INTERVAL 30 MINUTE`; **window functions** to find sequences (`lag(outcome) OVER (PARTITION BY src_ip ORDER BY ts)`).

**Pitfalls**: time zones (convert everything to UTC), IPs stored as text vs numbers, user names in different formats (`KFL\t.adeyemi`, `t.adeyemi@kfl.example`): normalise with `lower()` and string functions.

**Interactive:** Five sources, one table. Windows says TargetUserName, AWS says userIdentity.userName. Give them one form, and one query finds the thief in all of them.

## Watch it done

Wanjiru builds the `auth` view across Windows, Linux SSH, VPN and AWS, loads the S1 attacker IPs from a small CSV of indicators, and joins:

```sql
SELECT a.source, a.host, a.user, min(a.ts) first_seen, count(*) n
FROM auth a JOIN read_csv_auto('indicators.csv') i ON a.src_ip = i.ip
WHERE a.outcome = 'success'
GROUP BY ALL ORDER BY first_seen;
```

Three accounts across Lagos, Nairobi and AWS: two already known, one new (a VPN login by `s.okafor` from the Lagos attacker's IP, two days earlier). A new lead in ten seconds.

## Lab

1. Make sure DuckDB is installed as in the setup mission (`lil-check setup-check security-operations`), then load the S1 datasets from Missions 1, 3, 4 and 5 plus `SOC/S1/m6/vpn.csv`.
2. Create the normalised `auth` view over at least four sources, all in UTC, users normalised to lower-case short names.
3. Answer the eight questions in `SOC/S1/m6/questions.md` (from simple counts to multi-source joins and a window function finding "failures followed by success within 5 minutes from the same IP").
4. Save your SQL in `SOC/S1/m6/answers.sql` with `-- Q1` style comments.
5. Run `lil-check soc-s1-m6`. It runs your queries and compares the results.

## Your variation

Write the query that lists, per user, the number of distinct countries they signed in from (Entra data) in any 24-hour window, and explain one false positive it would produce.

## Check

Answer the questions in this Mission's check.

## Workplace note

SIEMs use their own query languages (KQL in Microsoft Sentinel, SPL in Splunk, ES|QL and Lucene in Elastic), but they are all SQL-like ideas: filter, aggregate, join, window. Analysts who think in SQL learn any SIEM language quickly. DuckDB is also widely used for fast, cheap analysis of exported logs.
