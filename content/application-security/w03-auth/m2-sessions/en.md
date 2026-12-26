---
id: m2-sessions
lang: en
title: "Sessions and tokens done right"
minutes: 150
outcomes:
  - "Manage sessions securely."
  - "Handle tokens safely."
  - "Defend session attacks."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Keep users logged in, safely

After login, the app must remember who the user is — and that memory is a target. Learn secure session management: how to issue, store and expire session identifiers or tokens safely, and defend the common session attacks, fixing an app's session handling.

## Concept

After authentication, a **session** (a cookie-stored session ID, or a token like a JWT) identifies the user on each request — and stealing or forging it means impersonating the user. Secure handling: session IDs must be **random and unguessable**, cookies marked **HttpOnly** (not readable by JavaScript, defeating theft via XSS), **Secure** (HTTPS only) and **SameSite** (defeating CSRF), sessions must **expire** and **invalidate on logout**, and be **regenerated on login** (defeating fixation). For tokens, understanding where they're stored and how they're validated matters. You fix an app's session handling to these standards — understanding each flag's attack it defends.

## Watch it done

Hawa fixes an app's cookies: HttpOnly so XSS can't steal the session, Secure so it's HTTPS-only, SameSite against CSRF, plus expiry and regeneration on login. 'The session is the keys to the account after login,' she says. 'Each cookie flag defends a specific attack. Set them right and a stolen or forged session gets much harder.'

## Lab

1. Identify session-handling weaknesses in an app (guessable IDs, missing cookie flags, no expiry).
2. Fix them: unguessable IDs, HttpOnly/Secure/SameSite cookies, expiry, logout invalidation, regeneration on login.
3. Explain which attack each measure defends.
4. Verify and commit.

## Your variation

Explain what HttpOnly defends against and why it matters even if you've also fixed XSS (defence in depth).

## Workplace note

Secure session management protects users after they log in — the window attackers most want to hijack. Knowing how to issue, protect and expire sessions, and which flag defends which attack, is essential secure-coding knowledge.
