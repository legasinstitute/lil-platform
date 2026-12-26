---
id: m2-payment-security
lang: en
title: "Securing a payment system end to end"
minutes: 150
outcomes:
  - "Secure the payment system's data and access."
  - "Protect secrets and APIs."
  - "Apply least privilege to money operations."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Lock down the money system

A payment system is a prime target, so it must be secured end to end: secrets protected, APIs authenticated and authorized, sensitive data encrypted, and least privilege applied to who and what can move money. Secure your payment system to the standard money demands.

## Concept

A payment system handles money and sensitive data, so it's a top target and must be secured thoroughly (drawing on application-security and secure-coding principles): **secrets** (API keys, provider credentials) never in code, injected at runtime, least-privilege; **APIs** that move money authenticated and authorized (only the right actors can initiate payments, refunds, transfers — and authorization checked server-side on every money operation); **sensitive data** (even tokens, customer data) protected, encrypted where appropriate; and **least privilege** throughout (who and what can move money, and how much, is tightly controlled — a compromised component shouldn't be able to drain accounts). You also log money operations for audit (W10). Securing your payment system to these standards — because the stakes are money — is essential. You harden your payment system across secrets, access, data and least privilege.

## Watch it done

Adama hardens the payment system: provider keys injected at runtime and least-privilege, every money-moving API authenticated and authorized server-side, sensitive data protected, and tight limits on what any component can do. 'A payment system is where the money is, so it is where the attackers are,' she says. 'Secrets, access, data, least privilege — locked down to the standard money demands. A compromised piece must not be able to drain the accounts.'

## Lab

1. Secure the payment system's secrets (out of code, runtime injection, least privilege).
2. Authenticate and authorize every money-moving API server-side (only the right actors, right operations).
3. Protect sensitive data and apply least privilege to money operations.
4. Commit the hardened system and a note on the security measures.

## Your variation

Explain why authorization on money operations must be especially strict, and give an example of a dangerous missing check.

## Workplace note

Securing a payment system end to end — secrets, access, data, least privilege — is essential because it's where the money is. Applying strict authorization and least privilege to money operations is exactly the security discipline that protects an organisation and its customers' funds.
