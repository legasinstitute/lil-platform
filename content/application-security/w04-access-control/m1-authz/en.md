---
id: m1-authz
lang: en
title: "Authorization: enforcing who can do what"
minutes: 150
outcomes:
  - "Distinguish authentication and authorization."
  - "Enforce access control server-side."
  - "Fix broken access control."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Control what users may do

Broken access control is the #1 web vulnerability. Learn the difference between authentication (who you are) and authorization (what you may do), why access control must be enforced on the server for every request, and fix broken access control in an app.

## Concept

**Authentication** proves identity; **authorization** decides what that identity may do — and confusing or under-enforcing the latter is the **most common serious web vulnerability**. The rules: access control must be **enforced server-side on every request** (never trust the client — hiding a button isn't security), checks must be **deny-by-default**, and a user must be authorized for the **specific resource and action**, not just logged in. The classic failure is checking login but not whether *this* user may access *this* resource. You fix broken access control in an app — learning to enforce it correctly and centrally.

## Watch it done

Hawa shows a broken check: the app confirms you're logged in but not that the record is yours. She fixes it to verify, server-side, that this user owns this resource, deny-by-default. 'Logged in is not the same as allowed,' she says. 'Authorization must be checked on the server, for every request, for the specific resource. That one idea fixes most access-control bugs.'

## Lab

1. Identify broken access control in an app (checks identity but not authorization for the resource/action).
2. Fix it: enforce authorization server-side, deny-by-default, for the specific resource and action.
3. Explain why client-side checks are not security.
4. Verify and commit.

## Your variation

Explain why 'hiding the button' or 'the API isn't documented' are not access control, with an example.

## Workplace note

Correct, server-side, deny-by-default authorization is the single highest-impact access-control skill — broken access control tops the OWASP Top 10. Enforcing it properly prevents users from reaching data and actions that aren't theirs.
