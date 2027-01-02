---
id: m4-web-server-logs
lang: en
title: "Web server logs"
minutes: 150
outcomes:
  - "Read nginx and Apache access and error logs, including proxied client IPs."
  - "Classify scanning, credential attacks, injection and web shells from logs."
  - "Separate attempts from successes using status codes, sizes and follow-on requests."
  - "Answer the management question — 'were we breached?' — with evidence."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Was the portal actually breached?

The customer portal's web-application-firewall dashboard shows 40,000 "attacks" last week. Management is alarmed. Most of it is noise — the internet scans everything, all the time. Tell me which of those 40,000, if any, *succeeded*, and show the evidence. I need one sentence for the board and the technical proof underneath it.

## Before you begin

The lab gives you a week of nginx access and error logs from behind a load balancer. You need `grep`, `awk`, DuckDB or Python, and URL-decoding (`python3 -c "import urllib.parse,sys; print(urllib.parse.unquote(sys.argv[1]))"`).

```console
$ wc -l SOC/S1/m4/portal/access.log
152394 SOC/S1/m4/portal/access.log
$ head -1 SOC/S1/m4/portal/access.log
10.20.0.9 - - [08/May/2027:00:00:04 +0000] "GET / HTTP/1.1" 200 1843 "-" "Mozilla/5.0" "198.51.100.23"
```

The one idea to hold: **a web log is full of attack *attempts*, and the SOC's job is to find the attack *successes*** — the handful that returned 200 and were followed by the attacker coming back for more. Attempts are constant and mostly harmless; a success changes the status code, changes the response size, and is followed by new requests to a URL that did not exist before (an uploaded shell, an admin page). That triad — **status, size, follow-on** — is how you turn "40,000 attacks" into "one breach, here is the file they uploaded and every command they ran."

## Concept

You parsed access logs in Computing Core. In the SOC the question changes from "what happened?" to "**did any attack succeed?**" — and the fields that answer it are status, size and what came next.

### Fields that decide attempt vs success

| Field | Reading it |
|---|---|
| status | `200`/`302` can mean success; `401/403/404` usually blocked or missing; `500` is an error the attacker caused — worth a look |
| size | a `200` whose body is far larger than normal for that URL may be data leaving |
| follow-on | a success is usually followed by *new* requests — an admin page, an uploaded file, a second command |
| real client IP | behind a proxy/load balancer/Cloudflare the first field is the proxy; the client is in `X-Forwarded-For` or `CF-Connecting-IP` **if logged** — check the log format before trusting any IP |

One raw nginx line carries all of these fields; the last quoted value is the real client the load balancer passed on:

```text
10.20.0.9 - - [08/May/2027:03:10:00 +0000] "POST /upload/invoice-scan.php.jpg HTTP/1.1" 200 51 "-" "curl/8.1" "203.0.113.99"
```

The first field (`10.20.0.9`) is the load balancer, not the attacker; `203.0.113.99` at the end is the client (`X-Forwarded-For`). The kit also gives you a parsed CSV so you can query fields directly rather than regex the raw line.

### Attack signatures

| Pattern | Example (decoded) | Meaning |
|---|---|---|
| Scanning | thousands of 404s for `/wp-admin`, `/.git/config`, `/.env` | automated discovery |
| SQL injection | `id=1' UNION SELECT`, `id=1 OR 1=1` | database attack |
| Path traversal | `../../etc/passwd`, `..%2f..%2f` | reading files off the server |
| Command injection | `;id`, `$(whoami)`, `|nc ` | running commands |
| Web shell | `POST /uploads/img_2041.php?cmd=whoami` → 200 | attacker control of the server |
| Credential stuffing | many `POST /login` 401, then one 302 | account takeover |

### Decode before you match

Attacks are usually URL-encoded (`%27` = `'`, `%2F` = `/`, sometimes double-encoded `%2527`). Decode first, or your searches miss the real payloads:

```bash
python3 -c "import urllib.parse,sys; print(urllib.parse.unquote(sys.argv[1]))" "id=1%27%20UNION%20SELECT"
# -> id=1' UNION SELECT
```

### The error log corroborates

`/var/log/nginx/error.log` (Apache `error.log`) shows what the application *did* with a request — PHP errors, a file-not-found path, an upstream failure. Successful exploitation very often leaves an error line at the exact second of the first success; line the two logs up by time.

**Interactive:** Attempt or success? Five suspicious requests — for each, ask what the server answered (status, size) and what the visitor did next.

## Watch it done

Wanjiru filters the 40,000 WAF hits:

- 38,900 are 404/403 from scanners — noise.
- 1,020 SQL-injection attempts all return **400** (the application validates the `id`) — blocked.
- But one IP **POSTs `invoice-scan.php`** through the document-upload form and gets **200**, then requests `GET /uploads/invoice-scan.php?c=id` → **200, 54 bytes**, then `?c=cat%20/var/www/.env` → **200, 1.2 KB**.

One query pulls the whole web-shell story out of 150,000 lines — a `200` on a PHP file in the uploads directory, then the commands run through it:

```sql
SELECT ts, url, status, size, xff
FROM read_csv_auto('SOC/S1/m4/portal/access_parsed.csv')
WHERE url ILIKE '%/uploads/%.php%' AND status = 200
ORDER BY ts;
-- ?c=id (54 bytes) then ?c=cat /var/www/.env (1.2 KB) = a shell, then data read
```

The size jump on the second command — 54 bytes for `id`, 1.2 KB for reading `.env` — is the secrets leaving. The error log at the upload second shows the file-type check was bypassed with a double extension (`invoice-scan.php.jpg` handled as PHP). "One real compromise, hidden inside 40,000 alerts," she writes. "The board sentence is: *40,000 attack attempts, one succeeded — an uploaded web shell — contained; the .env file was read, so all secrets in it are being rotated.*"

## Lab

The kit provides `SOC/S1/m4/portal/` — a week of nginx access and error logs (about 150,000 lines) behind a load balancer that logs the client in `X-Forwarded-For`.

1. **Classify** requests into scanning, SQL injection, traversal, command injection, credential attack and normal, using *decoded* URLs, and count each class:

```sql
SELECT count(*) FILTER (WHERE url ILIKE '%union%select%') AS sqli,
       count(*) FILTER (WHERE url ILIKE '%../%' OR url ILIKE '%..%2f%') AS traversal,
       count(*) FILTER (WHERE status = 404) AS not_found
FROM read_csv_auto('SOC/S1/m4/portal/access_parsed.csv');
```

2. **Decide success per class.** For each attack class, is there any request that *succeeded* (200/302 with a telling size or follow-on)? Show the evidence or state "all blocked".
3. **Find the web shell**: the upload request, the first command, every command afterwards (decoded), and the attacker's **real** IP (from `X-Forwarded-For`, not the load balancer).
4. **Write `SOC/S1/m4/findings.md`** with the one-sentence answer for management — "Was the portal breached?" — and the technical evidence beneath it.
5. Run `lil-check soc-s1-m4`.

**Try it yourself:** sort the access log by the *first* field (the connecting address) and count the top talkers. The number one will be the load balancer's own IP. Explain why blocking that "top attacker" would take the whole portal offline, and which field you must use instead.

## Common mistakes

- Matching raw URLs without decoding — `%27%20OR%201%3D1` slips straight past a search for `' OR 1=1`.
- Reporting attempt counts as if they were breaches; the WAF already counts attempts, the SOC finds successes.
- Trusting the first IP field behind a proxy — that is the load balancer; the client is in `X-Forwarded-For`/`CF-Connecting-IP`.
- Ignoring response size — a `200` that is ten times the normal body for that URL can be data exfiltration.
- Reading the access log alone; the error log at the same second often proves how the request succeeded.

## Go deeper

The `X-Forwarded-For` header can be *spoofed* by the client, so it is trustworthy only for the hop your own proxy added — a well-configured proxy overwrites or appends, and you trust the right-most value it controls, not a value the client could have injected. Getting this wrong means either blaming your own load balancer or trusting an attacker's forged address; it is worth reading your proxy's exact configuration once, carefully.

For SQL injection specifically, a **blind** attack returns the *same* status and size whether the guess was right or wrong, so you cannot tell success from the response alone — the tell is *timing* (a `SLEEP(5)` makes the request take five seconds) or a long series of near-identical requests probing one character at a time. You will meet the database side of this in Application Security; here, recognise the shape in the log.

**Think it through:** every SQL-injection attempt in your log returns 400, so you report "all blocked". A colleague says the database was still reached. How could both be true? *(A WAF can return 400 on the requests it recognises while a differently-encoded or blind payload it did not recognise returned 200 — "all the ones I matched were blocked" is not "all attempts were blocked". Search for the success pattern, not only the block pattern.)*

## Check yourself

1. Which three things together distinguish a successful web attack from an attempt?
2. You see `POST /upload` → 200, then `GET /uploads/x.php?c=id` → 200. What happened?
3. Behind a load balancer, which log field holds the real client IP, and what must be true for you to trust it?
4. Why decode URLs before classifying attacks?
5. A 200 response to a normal-looking URL is ten times the usual size. Why might that matter?

**Answers.**
1. Status (200/302 rather than 4xx), an unusual response size, and follow-on requests to new URLs — together they mean the attack did something, not just tried.
2. A web shell was uploaded (the POST succeeded) and then executed (`?c=id` ran a command) — the server is under the attacker's control.
3. `X-Forwarded-For` (or `CF-Connecting-IP`); you can trust only the portion your own proxy set, because clients can forge the header, so it is meaningful only if the proxy overwrites/appends it correctly.
4. Payloads are URL-encoded (and sometimes double-encoded); matching raw text misses them, so you would undercount attacks and miss the one that succeeded.
5. A much larger than normal body on a 200 can be data leaving — a `.env`, a database dump, a file read — so size is a success signal, not just a performance detail.

## Your variation

A colleague blocked the load balancer's IP address because "it was the top attacker". Write three sentences: what happened to the portal, why the log made the load balancer look like the attacker, and exactly what he should have blocked instead.

## Workplace note

WAF and IDS dashboards report *attempts*, which are constant on anything facing the internet. The SOC's value is telling decision-makers which attempts *mattered*. "40,000 attacks, one successful, contained, secrets rotated" is a sentence a board can act on; "40,000 attacks!" only causes panic. Learn to write the first kind.
