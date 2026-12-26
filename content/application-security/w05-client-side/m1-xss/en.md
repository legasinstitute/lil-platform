---
id: m1-xss
lang: en
title: "Cross-site scripting (XSS) and output encoding"
minutes: 150
outcomes:
  - "Explain how XSS works."
  - "Fix it with output encoding."
  - "Apply a content security policy."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop injected scripts running

XSS lets attackers run their script in other users' browsers via your app — stealing sessions, defacing pages, acting as the user. Learn how it happens and fix it correctly with context-aware output encoding and a content security policy, on your practice app.

## Concept

**XSS** happens when an app includes untrusted data in a page without proper **output encoding**, so data that contains markup/script executes in the victim's browser — letting an attacker steal sessions (hence HttpOnly cookies, W3), act as the user, or alter the page. It's injection again, in the browser context. The correct fix is **context-aware output encoding**: encode untrusted data for exactly where it's inserted (HTML body, attribute, JavaScript, URL) so it's treated as data, not code — modern frameworks do much of this automatically, which is why using them correctly matters. A **Content Security Policy (CSP)** adds defence in depth (restricting what scripts can run). You fix XSS with encoding and add a CSP.

## Watch it done

Hawa shows stored XSS: a comment containing a script runs for everyone who views it. She fixes it by ensuring the data is output-encoded for its HTML context (treated as text, not markup), and adds a CSP as a second layer. 'It's injection in the browser,' she says. 'Encode for the context so data stays data, and a CSP to catch what slips. HttpOnly cookies mean even a slip can't steal the session.'

## Lab

1. Identify XSS in your practice app (untrusted data rendered without proper encoding).
2. Fix it with context-aware output encoding (use the framework's protections correctly).
3. Add a Content Security Policy as defence in depth.
4. Verify and commit, explaining why encoding must be context-aware.

## Your variation

Explain how XSS, HttpOnly cookies (W3) and CSP combine as defence in depth — no single layer is the whole defence.

## Workplace note

Fixing XSS with correct output encoding protects every user of your app from having their session stolen or their browser abused. It's one of the most common web vulnerabilities, and context-aware encoding plus CSP is the correct, layered defence.
