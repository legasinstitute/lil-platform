---
id: m3-client-project
lang: en
title: "Project: harden an app's client-side security"
minutes: 150
outcomes:
  - "Fix all client-side vulnerabilities."
  - "Apply layered protections."
  - "Verify and document."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make the client side solid

Harden the client-side security of a practice app: fix XSS and CSRF throughout, apply a strong set of security headers and a content security policy, and verify the protections hold — producing an app whose browser-facing surface resists the common client-side attacks.

## Concept

This integrates the week into a hardened client-facing surface. You **fix XSS** everywhere (consistent context-aware encoding, framework protections used correctly), **fix CSRF** on all state-changing actions (tokens + SameSite), and apply a strong set of **security headers** (CSP, and the others that harden the browser's handling of your app) as defence in depth. You **verify** the protections hold and **document** the client-side security posture. The result is an app whose browser-facing surface — where users are directly attacked — resists the common client-side attacks through layered, consistent protection rather than scattered patches.

## Watch it done

Hawa hardens the whole client surface: XSS closed by consistent encoding, CSRF closed by tokens and SameSite, a strong CSP and security-header set, all verified. She documents the posture. 'The browser is where users get attacked directly,' she says. 'Consistent encoding, CSRF tokens, and a good header set make that surface genuinely hard to abuse.'

## Lab

1. Fix XSS and CSRF throughout a practice app (consistent, correct defences).
2. Apply a strong security-header set and a content security policy.
3. Verify the protections hold.
4. Document the client-side security posture; commit it.

## Your variation

Run your app's headers through a security-headers checker and record the before/after grade.

## Workplace note

A hardened client-side surface — consistent XSS/CSRF defences plus strong security headers — protects users where they're most directly attacked. Being able to harden it comprehensively, not patch by patch, is strong application-security work.
