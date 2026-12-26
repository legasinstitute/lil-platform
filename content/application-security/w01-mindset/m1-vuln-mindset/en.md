---
id: m1-vuln-mindset
lang: en
title: "The security mindset: trust boundaries and attacker thinking"
minutes: 120
outcomes:
  - "Think about software as an attacker and a defender."
  - "Identify trust boundaries."
  - "Explain why vulnerabilities happen."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Learn to see the weak points

Securing software starts with seeing where it can go wrong. Learn the security mindset — where untrusted input enters, where trust boundaries lie, what an attacker would try — and apply it to map the weak points of a simple KFL app. This is defensive work: you think like an attacker so you can defend like an engineer.

## Concept

Most vulnerabilities come from one root cause: **trusting input or actors you shouldn't**. The security mindset means asking, at every point: where does untrusted data enter (user input, uploads, API calls, even database values)? Where are the **trust boundaries** (between the browser and server, between services, between a user and their own vs others' data)? What would someone try to abuse? Defenders think this way not to attack others but to find and close gaps in their *own* software before attackers do. This course is entirely defensive: you work on a practice app you control, learning to find and *fix* weaknesses — the skill of building software that holds up.

## Watch it done

Hawa takes a simple KFL app and walks its trust boundaries: the login form (untrusted input), the API (untrusted callers), the file upload (untrusted files), the database (even stored data can be tainted). For each she notes what could go wrong. 'You can't defend what you can't see,' she says. 'We think like an attacker so we can build like an engineer who's one step ahead.'

## Lab

1. Take a simple app (a practice KFL app you control) and map where untrusted input enters.
2. Identify the trust boundaries (browser/server, user/user's data, service/service).
3. For each entry point, note what an attacker would try and what the defence is.
4. Commit an attack-surface / trust-boundary map with defensive notes.

## Your variation

Add one example of a 'trusted' source that shouldn't be fully trusted (e.g. data from your own database that originated as user input).

## Workplace note

The security mindset — seeing untrusted input and trust boundaries — is the foundation of all application security. Engineers who have it build software that resists attack; those who don't ship the vulnerabilities attackers live on.
