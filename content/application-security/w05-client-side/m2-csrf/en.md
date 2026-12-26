---
id: m2-csrf
lang: en
title: "CSRF and other client-side protections"
minutes: 150
outcomes:
  - "Explain CSRF."
  - "Defend with tokens and SameSite."
  - "Apply other client-side protections."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop forged requests

CSRF tricks a logged-in user's browser into making a request they didn't intend (e.g. changing their email). Learn how it works and defend it correctly — anti-CSRF tokens and SameSite cookies — plus other important client-side protections, on your practice app.

## Concept

**CSRF** (cross-site request forgery) abuses the fact that browsers send cookies automatically: a malicious page can make the victim's browser send an authenticated request to your app (e.g. a form that changes their password), and the app, seeing a valid session, obeys. The defences: **anti-CSRF tokens** (a secret, per-session token the attacker's page can't know, required on state-changing requests) and **SameSite cookies** (from W3 — the browser won't send the cookie on cross-site requests). You also apply other client-side protections (security headers, safe handling of redirects and CORS). You fix CSRF correctly and add the relevant protective headers, understanding what each defends.

## Watch it done

Hawa builds a CSRF demo page that would change a victim's email using their logged-in session — and shows the app wrongly obeying. She fixes it: a required anti-CSRF token the malicious page can't supply, plus SameSite cookies. 'The browser sends the cookie automatically — that's the trick,' she says. 'A token the attacker can't know, and SameSite, defeat it.'

## Lab

1. Identify CSRF exposure in your practice app (state-changing requests without CSRF protection).
2. Fix it with anti-CSRF tokens and SameSite cookies.
3. Add relevant security headers / client-side protections.
4. Verify and commit, explaining why CSRF works and how the defences stop it.

## Your variation

Explain why GET requests should never change state, and how that relates to CSRF defence.

## Workplace note

Defending CSRF correctly protects users from being tricked into unwanted actions through their own authenticated session. With tokens, SameSite and safe HTTP method usage, it's a well-understood defence every web developer should know.
