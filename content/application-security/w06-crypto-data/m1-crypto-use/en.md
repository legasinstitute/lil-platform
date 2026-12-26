---
id: m1-crypto-use
lang: en
title: "Using cryptography correctly"
minutes: 150
outcomes:
  - "Protect data in transit and at rest."
  - "Use crypto libraries correctly."
  - "Avoid common crypto mistakes."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Protect data the right way

Cryptography protects data, but only when used correctly — misuse is a top cause of real failures. Learn to protect data in transit (TLS) and at rest, use well-vetted crypto libraries correctly, and avoid the classic mistakes, fixing data protection in an app.

## Concept

You don't invent cryptography; you use it correctly. The essentials: **data in transit** must use **TLS** (HTTPS everywhere — never send credentials or sensitive data over plain HTTP); **data at rest** that's sensitive should be **encrypted** with vetted libraries; and the cardinal rule is **use standard, well-reviewed crypto libraries and algorithms correctly, never roll your own**. The classic failures are using broken/weak algorithms, misusing a library (reused IVs, hardcoded keys, ECB mode), or confusing encryption with hashing. You fix an app's data protection — ensuring TLS, encrypting sensitive data at rest correctly, and using the right primitives for the right job.

## Watch it done

Hawa finds sensitive data sent over plain HTTP and stored unencrypted. She fixes it: TLS enforced, sensitive-at-rest data encrypted with a vetted library used correctly, and the right primitive for each job (hashing for passwords — W3, encryption for recoverable data). 'Never roll your own crypto, and never misuse the library,' she says. 'Right tool, right job, vetted implementation. That's almost all of it.'

## Lab

1. Identify data-protection weaknesses in an app (plain HTTP, unencrypted sensitive data, weak/misused crypto).
2. Fix them: enforce TLS; encrypt sensitive data at rest with a vetted library used correctly.
3. Use the right primitive for each job (hashing vs encryption).
4. Verify and commit, explaining the 'never roll your own' rule and a classic misuse you avoided.

## Your variation

Explain the difference between hashing and encryption and when each is the right tool.

## Workplace note

Using cryptography correctly — TLS, vetted libraries, right primitive for the job, never rolling your own — protects sensitive data properly. Crypto misuse is a top real-world failure, so knowing correct use is essential secure-coding knowledge.
