---
id: m3-parsing-log-lines
lang: en
title: "Parsing log lines"
minutes: 150
outcomes:
  - "Split structured log lines into fields with str methods and regular expressions."
  - "Parse web server access logs and application key=value logs."
  - "Produce counts, time series and anomalies from parsed logs."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Who is hammering the customer portal?

The customer portal was slow yesterday afternoon. Its web server logs are in the standard access-log format. Find out: requests per minute, the busiest IP addresses, error rates, and whether anything looks like an attack (for example someone trying many logins or scanning for admin pages).

## Concept

Logs are text, but usually **structured**. Two common shapes:

**Key=value application logs** (Week 3):
`2027-02-14T13:05:22Z ERROR auth login failed user=fkoroma ip=203.0.113.45`

```python
ts, level, component, *rest = line.split(" ")
fields = dict(part.split("=", 1) for part in rest if "=" in part)
```

**Web server access logs** (Combined Log Format, used by Apache and nginx):
`203.0.113.45 - - [14/Feb/2027:13:05:22 +0000] "POST /login HTTP/1.1" 401 512 "-" "Mozilla/5.0"`

A **regular expression** with named groups extracts the fields:

```python
import re
LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\S+)')
m = LINE.match(line)
if m:
    ip, path, status = m["ip"], m["path"], int(m["status"])
```

Parse the time with `datetime.strptime(t, "%d/%b/%Y:%H:%M:%S %z")`.

**From fields to answers**

- `collections.Counter` for top IPs, paths and statuses.
- Group by minute for a **time series**: `ts.replace(second=0)`.
- **Anomalies:** many 401s from one IP to `/login` (password guessing), many 404s across admin-like paths (`/wp-admin`, `/.env`, `/phpmyadmin`: scanning), sudden request spikes.

Always count **unparsed lines**; a format change should not go unnoticed.

**Interactive:** A log line split into fields. One line from a web server holds six facts. Pull them out, and then use twenty thousand of them.

## Watch it done

Kwame parses 20,000 lines: 19,994 parsed, 6 malformed. Requests per minute jump from about 40 to 900 at 14:02. One IP made 8,400 requests, 8,100 of them `POST /login` with status 401 in 20 minutes: password guessing. Another IP requested 300 different paths like `/.env` and `/wp-login.php`, all 404: an automated scanner. He writes a short findings note with the evidence and recommends rate limiting on `/login` and blocking both IPs.

## Lab

1. Write `parse_access.py` for `CC/W07/logs/portal-access.log` (Lab Kit; about 20,000 invented lines) that reports: parsed and unparsed counts, top 5 IPs, status code counts, requests per minute (to `per-minute.csv`), and any IP with more than 100 failed logins or more than 50 distinct 404 paths.
2. Write a 10-line findings note `CC/W07/portal-findings.md`: what happened, evidence (numbers, times, IPs), and two recommended actions.
3. Run `lil-check cc-w07-m3`.

## Your variation

A colleague wants to block every IP that ever got a 404. Explain what would go wrong.

## Check

Answer the questions in this Mission's check.

## Workplace note

This is the daily work of security operations and site reliability teams. SIEM platforms parse logs with the same patterns you wrote; when a parser silently fails, attacks are missed, which is why counting unparsed lines matters.
