---
id: m1-capstone-build
lang: en
title: "Capstone part 1: threat model, remediate and secure an app"
minutes: 240
outcomes:
  - "Secure a whole application end to end."
  - "Threat model, remediate and test it."
  - "Produce evidence of its security."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make an app genuinely secure, and prove it

Take a deliberately-vulnerable practice application and secure it end to end: threat model it, find and fix its vulnerabilities across every class, add a security testing regime, protect its data, secure its dependencies, and produce the evidence that it's now genuinely secure. Everything from the course, applied to make one app defensibly secure.

## Concept

The capstone is the whole discipline applied to one app. Starting from a deliberately-vulnerable practice app you control, you: **threat model** it (W9) to understand its risks; **find and fix** vulnerabilities across every class — injection (W2), auth and sessions (W3), access control (W4), XSS/CSRF (W5), crypto/secrets/data (W6), dependencies (W7); apply **secure-design** improvements (W9); add a **security testing regime** (W8, in CI); and produce **evidence** — before/after assessment, test results, a security posture document with residual risk. The deliverable is an app that's defensibly secure, with the evidence to show it, built using the systematic, professional approach the whole course taught. This is what securing a real application actually looks like.

## Watch it done

Hawa takes the vulnerable app and transforms it: threat-modeled, every vulnerability class found and fixed, data protected, dependencies secured, a security testing regime in CI, and a posture report with before/after evidence and honest residual risk. 'From riddled with holes to defensibly secure, systematically, with proof,' she says. 'That's the job. Now defend your work.'

## Lab

1. Take a deliberately-vulnerable practice app and threat model it.
2. Find and fix vulnerabilities across every class (injection, auth, access control, XSS/CSRF, crypto/secrets/data, dependencies).
3. Add a security testing regime (CI) and apply secure-design improvements.
4. Produce evidence: before/after assessment, test results, a security posture document with residual risk; commit everything.

## Your variation

Add one security feature beyond fixing bugs (e.g. MFA, a strong CSP, audit logging) and explain its value.

## Workplace note

An application secured end to end — threat-modeled, remediated across every vulnerability class, tested, and evidenced — is the centrepiece that proves you can make real software defensibly secure. It's the whole discipline, demonstrated on one app, exactly as the job requires.
