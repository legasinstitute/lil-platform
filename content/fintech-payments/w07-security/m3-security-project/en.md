---
id: m3-security-project
lang: en
title: "Project: a secure payment integration"
minutes: 150
outcomes:
  - "Produce a secure, tokenized payment integration."
  - "Combine data protection, access and reliability."
  - "Document the security posture."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Deliver a payment integration that's secure by design

Produce a secure payment integration for KFL: tokenized (no card data), with protected secrets, authorized money operations, reliable (idempotent) processing, and a documented security posture — a payment integration that's secure by design, the way money must be handled.

## Concept

This integrates security with the course so far into a **secure payment integration** for KFL. It's **tokenized** (W7.1 — no card data in your systems), with **protected secrets** and **authorized money operations** (W7.2), **reliable** processing (W5 — idempotent, so no double charges even under attack/retry), tied correctly to your **ledger** (W4), and with a documented **security posture** (what's protected, how, the PCI scope, residual risk). This is a payment integration that's **secure by design** — where the security isn't bolted on but built into how it handles money and data. Producing one demonstrates you can build payment functionality that's safe to run with real money (even though you build and test in a safe test environment): the combination of correctness, reliability and security that handling money actually requires. It's the kind of work that distinguishes serious fintech engineering.

## Watch it done

Adama delivers the secure integration: tokenized (no card data), secrets protected, money operations authorized and idempotent, tied to the ledger, with a documented security posture and PCI scope. 'Secure by design — the security is in how it handles money, not bolted on after,' she says. 'Correct, reliable, and secure together. That combination is what handling money requires, and what makes this real fintech engineering.'

## Lab

1. Produce a secure payment integration: tokenized (no card data), protected secrets, authorized money operations.
2. Make processing reliable (idempotent) and correctly tied to your ledger.
3. Document the security posture (what's protected, how, PCI scope, residual risk).
4. Commit the secure integration and documentation.

## Your variation

Add a threat-model note: the main ways this payment integration could be attacked and how your design defends each.

## Workplace note

A secure-by-design payment integration — tokenized, secrets-protected, authorized, reliable, documented — combines the correctness, reliability and security that handling money requires. Producing one demonstrates exactly the serious fintech-engineering competence that organisations handling money need.
