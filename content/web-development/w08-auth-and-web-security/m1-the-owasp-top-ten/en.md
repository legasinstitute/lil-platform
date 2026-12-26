---
id: m1-the-owasp-top-ten
lang: en
title: "The web's real threats (OWASP Top 10)"
minutes: 180
outcomes:
  - "Explain the main web vulnerability classes with examples."
  - "Find an injection and an XSS flaw in sample code."
  - "State the standard fix for each."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Before we add logins, understand the threats

We are about to handle customer accounts and data. If you do not know how web apps get broken into, you will build the holes in yourself. Learn the **OWASP Top 10** — the industry's list of the most common, most damaging web flaws — and find two of them in this deliberately vulnerable sample code.

## Concept

The **OWASP Top 10** names the flaw classes that cause most real breaches. The ones you meet constantly in web code:

- **Injection** (incl. SQL injection): untrusted input is executed as code. *Fix:* parameterised queries (week 7), never string-built SQL/commands.
- **Cross-Site Scripting (XSS)**: attacker HTML/JS runs in another user's browser because you inserted untrusted text as markup. *Fix:* insert text as text (`textContent`, React's default escaping); never `innerHTML` with user input; set a Content-Security-Policy.
- **Broken Access Control**: users reach things they should not (another customer's parcel). *Fix:* check authorisation on the server for every request, by the logged-in user — never trust the front-end.
- **Identification & Authentication failures**: weak password handling, guessable sessions. *Fix:* proper hashing and session management (next module).
- **Security Misconfiguration / Vulnerable Components**: default passwords, out-of-date libraries. *Fix:* harden config; keep dependencies patched.
- **Cryptographic failures / Sensitive Data Exposure**: secrets in code, data sent in the clear. *Fix:* secrets in env vars, HTTPS everywhere, hash passwords.

The mindset: **never trust input, always check on the server, store secrets safely.**

## Watch it done

Kojo reads the sample: a search route that builds SQL with `` `... WHERE id = '${req.query.id}'` `` — SQL injection; and a comment feature that does `el.innerHTML = comment` — stored XSS. He proves the first by passing `' OR '1'='1` (returns everything) and the second by posting `<img src=x onerror=alert(1)>`. Then he fixes them: parameterise the query, switch to `textContent`. Both holes close.

## Lab

1. Open the provided vulnerable sample (or recreate the two patterns above in a tiny app).
2. Find and demonstrate the SQL injection and the XSS: show an input that exploits each (locally, your own app only).
3. Fix both: parameterise the query; render user text with `textContent`/escaping. Re-test; the exploits fail.
4. Write a short note mapping each flaw to its OWASP category and its fix. Commit.

## Your variation

Find the broken access control: an endpoint that returns a parcel by id without checking it belongs to the requesting customer. Describe the fix (authorise on the server by the logged-in user) — you will implement it after adding auth next module.

## Workplace note

Every web developer is expected to know the OWASP Top 10 by name and to recognise injection and XSS on sight. Being the person who spots "that's string-built SQL" or "that's innerHTML with user input" in review prevents the breaches that make the news.
