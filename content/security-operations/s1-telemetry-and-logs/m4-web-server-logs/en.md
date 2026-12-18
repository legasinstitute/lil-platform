---
id: m4-web-server-logs
lang: en
title: "Web server logs"
minutes: 150
outcomes:
  - "Read web access and error logs from nginx and Apache, including proxied client IPs."
  - "Detect scanning, credential attacks, injection attempts and web shells from logs."
  - "Separate attack attempts from successful attacks using status codes and follow-on requests."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Was the portal actually breached?

The customer portal's WAF dashboard shows 40,000 "attacks" last week. Management is alarmed. Most are probably noise. Tell me which, if any, succeeded, and show the evidence.

## Concept

You parsed access logs in Computing Core Week 7. In the SOC the question changes from "what happened?" to "**did any attack succeed?**"

**Fields that decide it**

- **Status**: `200` with a response size that differs from normal; `302` redirect after login (success); `401/403/404` (failed or blocked); `500` (an error the attacker caused, worth checking).
- **Size**: a 200 with an unusually large body for that URL may be data leaving.
- **Follow-on requests**: an attacker who succeeds usually comes back to new URLs (an admin page, an uploaded file).
- **Real client IP**: behind a load balancer or Cloudflare, the first field is the proxy; the client is in `X-Forwarded-For` or `CF-Connecting-IP`, if the server logs it. Check the log format before trusting the IP.

**Attack signatures**

| Pattern | Example | Meaning |
|---|---|---|
| Scanning | thousands of 404s for `/wp-admin`, `/.git/config`, `/.env` | Automated discovery |
| SQL injection | `id=1' UNION SELECT`, `%27%20OR%201%3D1` | Database attack (Computing Core Week 9) |
| Path traversal | `../../etc/passwd`, `..%2f..%2f` | Reading files |
| Command injection | `;id`, `$(whoami)`, `\|nc ` | Running commands |
| Web shell | `POST /uploads/img_2041.php?cmd=whoami` returning 200 | Attacker control of the server |
| Credential stuffing | many `POST /login` with 401 then a 302 | Account takeover |

**URL decoding**: attacks are often encoded (`%27` = `'`, `%2F` = `/`); decode before matching (`urllib.parse.unquote`, sometimes twice).

**Error logs** (`/var/log/nginx/error.log`, Apache `error.log`) show what the application did with a request: PHP errors, file-not-found paths, upstream failures. Successful exploitation often leaves an error just before the first success.

**Visual:** the linked view "Attempt or success?" lists 12 suspicious requests; click one to see its status, size, the next requests from the same IP, and the error log lines at that second.

## Watch it done

Wanjiru filters 40,000 WAF hits: 38,900 are 404/403 from scanners. 1,020 SQL-injection attempts all return 400 (the app validates IDs). But one IP uploaded `invoice-scan.php` through the document upload form (200), then requested `/uploads/invoice-scan.php?c=id` (200, 54 bytes), then `?c=cat%20/var/www/.env` (200, 1.2 KB). The error log at the upload second shows the file type check was bypassed with a double extension. One real compromise, hidden among 40,000 alerts.

## Lab

The kit provides `SOC/S1/m4/portal/` with a week of nginx access and error logs (about 150,000 lines) behind a load balancer that logs `X-Forwarded-For`.

1. Classify requests into scanning, SQL injection, traversal, command injection, credential attacks and normal, using decoded URLs. Count each.
2. For each class, decide whether any attempt succeeded; show the evidence.
3. Find the web shell: upload request, first command, every command afterwards (decoded), and the attacker's real IP.
4. Write `SOC/S1/m4/findings.md` with a short answer for management ("Was the portal breached?") and the technical evidence.
5. Run `lil-check soc-s1-m4`.

## Your variation

A colleague blocked the load balancer's IP address because "it was the top attacker". What happened, and what should he have blocked?

## Check

Answer the questions in this Mission's check.

## Workplace note

WAF and IDS dashboards report attempts, which are constant on any internet-facing service. The SOC's value is telling decision-makers which attempts matter. "40,000 attacks, 1 successful, contained" is a useful message; "40,000 attacks!" is not.
