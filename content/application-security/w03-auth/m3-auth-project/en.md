---
id: m3-auth-project
lang: en
title: "Project: secure an app's authentication and sessions"
minutes: 150
outcomes:
  - "Secure an app's full auth flow."
  - "Apply correct standards throughout."
  - "Verify and document."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make an app's identity layer solid

Secure the complete authentication and session layer of a practice app: correct password storage, brute-force defence, secure sessions, safe logout and account recovery — the whole identity flow, fixed to standard, verified and documented. This is the layer attackers target first.

## Concept

This integrates the week into a solid identity layer — the thing attackers probe first. You secure the **whole flow**: registration and login (correct hashing, no enumeration), **sessions** (secure cookies, expiry, regeneration), **logout** (real invalidation), and **account recovery** (a common weak point — secure reset tokens, not security questions or guessable links). You verify each piece against its standard and document the identity layer's security. Done right, this layer resists account takeover even under attack and even if other parts fail — which is the goal, because compromised identity is the fastest path to a breach.

## Watch it done

Hawa secures the whole identity layer: argon2 passwords, rate-limited login with no enumeration, secure sessions, real logout invalidation, and a secure password-reset flow with single-use expiring tokens. She documents it all. 'Identity is where attackers start,' she says. 'Harden the whole flow — login, session, logout, recovery — and you close the fastest path to a breach.'

## Lab

1. Secure a practice app's full auth flow: registration/login, sessions, logout, account recovery.
2. Apply correct standards throughout (hashing, cookie flags, token handling, no enumeration).
3. Verify each piece and document the identity layer's security.
4. Commit the secured auth layer and documentation.

## Your variation

Pay special attention to the password-reset flow and explain why it's a common weak point and how you secured it.

## Workplace note

A fully secured identity layer — login, session, logout, recovery — resists the account-takeover attacks that cause many breaches. Being able to secure the whole flow to standard is core, high-value application-security work.
