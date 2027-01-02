---
id: m6-sql-over-logs-with-duckdb
lang: en
title: "SQL over logs with DuckDB"
minutes: 180
outcomes:
  - "Load JSON, CSV and Parquet logs into DuckDB and query them with SQL."
  - "Normalise fields from different sources into one common schema."
  - "Join sources on user, host, IP and time windows to follow an attacker across logs."
  - "Find a sequence of events (failure then success) with a window function."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** One question, five log sources

Our SIEM licence caps how much we can ingest, so analysts often answer questions straight from exported logs. Learn DuckDB — it reads every format we export (JSON, CSV, Parquet) directly, and it is fast enough for millions of events on your own laptop.

Then answer the question the night shift could not: *which accounts logged in from the attacker's IPs, anywhere in KFL, this month?* The IPs are in the indicator list from Mission 3. The logins are spread across Windows, Linux, the VPN and AWS. One analyst spent an afternoon on it by opening files one at a time. I want it answered in one query.

## Before you begin

You need DuckDB installed from the setup mission, and the S1 datasets from Missions 1, 3, 4 and 5 plus `SOC/S1/m6/vpn.csv`.

```console
$ lil-check setup-check security-operations
duckdb 1.1.x ... ok
$ duckdb -c "SELECT 'ready'"
┌─────────┐
│ 'ready' │
├─────────┤
│ ready   │
└─────────┘
```

The one idea to hold: **an attacker is one actor, but your logs record them as a dozen strangers** — `KFL\t.adeyemi` in a Windows event, `t.adeyemi@kfl.example` in AWS, an IP in the VPN log, a different clock in each. The whole craft of this mission is *normalisation*: pull the five shapes into one table with one set of column names, one time zone and one form for each user, so that a single join can follow one person across all of them. Do that and the night shift's afternoon becomes ten seconds. Skip it and every correlation you try will quietly miss half the evidence.

## Concept

### DuckDB reads your files directly

**DuckDB** is a free, embedded analytical database — no server, no import step. You point SQL straight at a file:

```sql
-- Windows events exported as JSON lines
SELECT EventID, count(*) AS n FROM read_json_auto('lagos-dc.jsonl') GROUP BY EventID ORDER BY n DESC;
-- CloudTrail, with nested fields reached by a dot
SELECT eventTime, eventName, userIdentity.userName AS user, sourceIPAddress
FROM read_json_auto('cloudtrail.jsonl') WHERE eventSource = 'iam.amazonaws.com';
-- CSV and Parquet, the same way
SELECT * FROM read_csv_auto('vpn.csv') LIMIT 5;
SELECT * FROM 'zeek_conn.parquet' WHERE "id.resp_p" = 443;
```

Run it as the `duckdb` command-line tool, or from Python (`pip install duckdb`, then `duckdb.sql("...").df()`). The functions you will use most:

| Function | Reads |
|---|---|
| `read_json_auto('f.jsonl')` | JSON and JSON-lines, guessing the columns |
| `read_csv_auto('f.csv')` | CSV, guessing types and the header |
| `'f.parquet'` | Parquet, directly by filename |
| `read_json_auto('logs/*.jsonl')` | every file that matches, in one query |

### Normalise into one shape

Each source names the same thing differently. Decide one target schema — say `ts, source, host, user, src_ip, action, outcome` — and define a view that maps every source onto it:

```sql
CREATE VIEW auth AS
SELECT TimeCreated::TIMESTAMP AS ts, 'windows' AS source, Computer AS host,
       lower(TargetUserName) AS user, IpAddress AS src_ip,
       'logon' AS action,
       CASE EventID WHEN 4624 THEN 'success' ELSE 'failure' END AS outcome
FROM read_json_auto('lagos-dc.jsonl') WHERE EventID IN (4624, 4625)
UNION ALL
SELECT ts::TIMESTAMP, 'linux', host, lower(user), src_ip, 'ssh', outcome
FROM read_csv_auto('ssh-parsed.csv')
UNION ALL
SELECT eventTime::TIMESTAMP, 'aws', 'aws', lower(userIdentity.userName), sourceIPAddress, eventName,
       CASE WHEN errorCode IS NULL THEN 'success' ELSE 'failure' END
FROM read_json_auto('cloudtrail.jsonl');
```

Three things make a normalised view trustworthy:

| Field | The trap | The fix |
|---|---|---|
| time | each source in its own zone | convert everything to UTC: `ts AT TIME ZONE 'Africa/Lagos'` → store UTC |
| user | `KFL\t.adeyemi`, `t.adeyemi@kfl.example`, `T.Adeyemi` | `lower()` and strip the domain with `split_part` |
| IP | stored as text in one source, trimmed in another | cast consistently; `trim()` before comparing |

### Time windows and sequences

Grouping by time needs a bucket, and finding a *sequence* needs a window function that can see the previous row:

```sql
-- events per hour
SELECT date_trunc('hour', ts) AS hour, count(*) FROM auth GROUP BY hour ORDER BY hour;
-- the previous outcome for the same source IP, in time order
SELECT ts, src_ip, user, outcome,
       lag(outcome) OVER (PARTITION BY src_ip ORDER BY ts) AS previous
FROM auth;
```

`lag()` is how you express "a failure *followed by* a success" — the signature of a guessed or sprayed password that finally worked.

### Pitfalls that cost real investigations

| Pitfall | What it does |
|---|---|
| mixed time zones | a correlation window misses events that really were seconds apart |
| user names in different formats | the same person looks like three people and the join misses them |
| IPs as text vs trimmed | `'203.0.113.77 '` ≠ `'203.0.113.77'`, so the join silently drops rows |
| `read_json_auto` guessing a column as the wrong type | a later comparison fails quietly; check with `DESCRIBE` |

**Interactive:** Five sources, one table. Windows says `TargetUserName`, AWS says `userIdentity.userName`. Give them one form, and one query finds the thief in all of them.

## Watch it done

Wanjiru answers the ticket. She builds the `auth` view across Windows, Linux SSH, VPN and AWS, loads the attacker IPs from the Mission 3 indicator list, and joins authentications to indicators:

```sql
SELECT a.source, a.host, a.user, min(a.ts) AS first_seen, count(*) AS n
FROM auth a
JOIN read_csv_auto('indicators.csv') i ON trim(a.src_ip) = trim(i.ip)
WHERE a.outcome = 'success'
GROUP BY ALL
ORDER BY first_seen;
```

```text
 source │ host      │ user       │ first_seen          │ n
────────┼───────────┼────────────┼─────────────────────┼───
 vpn    │ vpn-gw    │ s.okafor   │ 2027-05-09 21:14:02 │ 1
 windows│ lagos-dc  │ t.adeyemi  │ 2027-05-11 02:03:55 │ 4
 aws    │ aws       │ t.adeyemi  │ 2027-05-11 02:31:10 │ 2
```

Three accounts from the attacker's IPs, across Lagos, the VPN and AWS. Two — `t.adeyemi` — were already known from Mission 3. The third is new: a VPN login by `s.okafor` **two days earlier**, from the same Lagos IP. "That is a new lead," she says, "and it took ten seconds because the five sources were already one table. The two days earlier is the part that matters — it may be where this actually started."

## Lab

### Part A. Load and normalise

1. Confirm DuckDB is installed (`lil-check setup-check security-operations`), then load the S1 datasets from Missions 1, 3, 4 and 5, plus `SOC/S1/m6/vpn.csv`. Check each loads and look at its columns:

```console
$ duckdb -c "DESCRIBE SELECT * FROM read_json_auto('lagos-dc.jsonl')"
$ duckdb -c "SELECT count(*) FROM read_csv_auto('vpn.csv')"
```

2. Create the normalised `auth` view over **at least four** sources (Windows, Linux SSH, VPN, AWS), all timestamps in UTC, all user names reduced to lower-case short form. Prove the normalisation worked:

```sql
SELECT source, count(*) AS rows, count(DISTINCT user) AS users FROM auth GROUP BY source;
SELECT DISTINCT user FROM auth ORDER BY user LIMIT 20;   -- should be one clean form each
```

### Part B. Answer the eight questions

3. Answer the eight questions in `SOC/S1/m6/questions.md` — from simple counts to multi-source joins and the window-function question (a failure followed by a success within five minutes for the same user from the same IP). They build from easy to hard:

| # | Skill it exercises |
|---|---|
| 1 | group and order (`GROUP BY … ORDER BY n DESC`) |
| 2 | filter, aggregate, `HAVING` |
| 3 | join across sources on IP + the indicator list |
| 4 | `count(DISTINCT host)` with a date filter |
| 5 | count with a conditional (`count(*) FILTER (WHERE errorCode IS NOT NULL)`) |
| 6 | two conditional counts in one row (failed vs successful per hour) |
| 7 | a window function over `(user, src_ip)` ordered by time |
| 8 | `min(ts)` across the whole union for two indicator IPs |

Question 7 is the one to slow down on:

```sql
WITH seq AS (
  SELECT ts, src_ip, user, outcome,
         lag(outcome) OVER (PARTITION BY src_ip, user ORDER BY ts) AS prev,
         ts - lag(ts) OVER (PARTITION BY src_ip, user ORDER BY ts) AS gap
  FROM auth)
SELECT DISTINCT src_ip, user FROM seq
WHERE prev = 'failure' AND outcome = 'success' AND gap <= INTERVAL 5 MINUTE;
```

4. Save your SQL in `SOC/S1/m6/answers.sql` with `-- Q1`, `-- Q2` … comments so each answer is findable.
5. Run `lil-check soc-s1-m6`. It runs your queries and compares the result sets; aim for at least 7 of 8 matching.

**Try it yourself:** before you run question 3, predict how many rows it returns if you forget the `trim()` on both sides of the IP join and one source stores its IPs with a trailing space. Then introduce that bug deliberately and confirm the count you predicted.

## Common mistakes

- Joining on time without converting to UTC first — the match window lands in the wrong place and finds nothing.
- Leaving user names in their native formats, so `KFL\t.adeyemi` and `t.adeyemi@kfl.example` never match and the attacker looks like two people.
- Trusting `read_*_auto` to guess every type right — run `DESCRIBE` and cast the columns that matter (IPs and timestamps) yourself.
- Writing one giant query instead of a view plus small queries — the view is testable once and reused eight times.
- Comparing IPs as text without `trim()`; a single trailing space drops the row silently.

## Go deeper

DuckDB reads files **lazily and column by column**, so a query that touches three columns of a Parquet file never reads the other forty — which is why it answers questions over millions of events on a laptop that would choke a row-by-row tool. For repeated work, load once into a persistent database file (`duckdb soc.db`) and `CREATE TABLE auth AS SELECT …`; for one-off exports, querying the files directly is enough.

The same normalise-then-join idea is exactly what a SIEM does for you behind its query language, and what "data lake" security tooling does at scale with the same SQL. Learning it here, in the open, means you understand what the expensive product is doing — and you can still answer the question the day the licence runs out.

**Think it through:** your join on `src_ip` returns far fewer rows than you expected, though you can see matching IPs by eye in both files. What are the two most likely causes, and which one does `SELECT '"' || src_ip || '"' FROM auth LIMIT 5` help you find? *(Whitespace around one side — the quoted output makes a trailing space visible — or a type mismatch, text vs a parsed IP type; `DESCRIBE` finds the second.)*

## Check yourself

1. Which function loads a JSON-lines file, and which loads a CSV?
2. Why must timestamps be converted to UTC before joining sources on time?
3. `KFL\t.adeyemi` and `t.adeyemi@kfl.example` should match. Name two string operations that get them to one form.
4. You want source IPs where a failure is followed by a success for the same user. Which SQL feature expresses "followed by"?
5. A join on IP returns too few rows although matching values are visible in both files. Name the single most common cause.

**Answers.**
1. `read_json_auto('f.jsonl')` for JSON/JSON-lines; `read_csv_auto('f.csv')` for CSV. Parquet is read directly by `'f.parquet'`.
2. Because a correlation window (for example "within five minutes") compares the raw timestamps; if each source is in its own zone, events that really were seconds apart look hours apart and the window misses them.
3. `lower()` to fix case, and stripping the domain/prefix with `split_part(user, '@', 1)` or replacing the `KFL\` prefix — reduce both to `t.adeyemi`.
4. A window function — `lag(outcome) OVER (PARTITION BY user, src_ip ORDER BY ts)` — which exposes the previous row's outcome so "failure then success" becomes a row test.
5. Whitespace or a type mismatch on the join key — most often a trailing space on one side; `trim()` both sides (and cast both to the same type) before comparing.

## Your variation

Write the query that lists, per user, the number of distinct countries they signed in from (use the Entra/AWS location data) in any 24-hour window, and explain one false positive it would produce. (A VPN or a mobile network whose egress is in another country, or genuine travel, will look like "impossible travel" when it is not — which is why this signal needs a second piece of evidence before it becomes an alert.)

## Workplace note

Every SIEM has its own query language — KQL in Microsoft Sentinel, SPL in Splunk, ES|QL and Lucene in Elastic — but they are all the same four ideas you used here: filter, aggregate, join, window. An analyst who thinks in SQL learns any of them in a week. And DuckDB itself is now a common tool in real SOCs for fast, cheap analysis of exported logs, so the thing you practised is not a teaching toy — it is on the job.
