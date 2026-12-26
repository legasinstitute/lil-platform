---
id: m2-auditability
lang: en
title: "Auditability: records that prove what happened"
minutes: 150
outcomes:
  - "Design audit trails for money operations."
  - "Make records immutable and complete."
  - "Support audit and investigation."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Make the system able to prove what it did

A money system must be able to prove exactly what it did and why — for audits, disputes, investigations and regulators. Learn to design auditability: immutable, complete audit trails of every money operation, so the system can always answer 'what happened, when, and who did it?'.

## Concept

**Auditability** means the system can **prove what happened**: every money operation (payment, refund, transfer, limit change, manual action) is recorded in an **immutable audit trail** with who did it, when, what changed, and why. This is required for **regulatory compliance** (regulators demand records), **disputes** (proving what a customer was or wasn't charged), **investigations** (fraud, errors), and **internal control** (who did what). Your double-entry ledger (W2) already provides an immutable, complete record of money movements — auditability extends this to **all** significant actions, especially manual or administrative ones (someone adjusted a balance, overrode a limit, issued a refund). The audit trail must be **complete** (no significant action unrecorded) and **immutable** (append-only, tamper-evident). You design and implement audit trails for your payment system so it can always answer 'what happened and who did it?'.

## Watch it done

Adama adds audit trails: every money operation and every administrative action (a manual refund, a limit override) recorded immutably — who, when, what, why. 'A money system must be able to prove exactly what it did,' she says. 'For auditors, disputes, investigations. The ledger proves the money moves; the audit trail proves every action — complete and immutable, so there is always an answer to what happened.'

## Lab

1. Design and implement audit trails for your payment system (every money operation and administrative action).
2. Record who, when, what changed, and why; make it immutable (append-only, tamper-evident).
3. Ensure completeness (no significant action unrecorded).
4. Commit the audit-trail implementation with tests (an action recorded; immutability enforced).

## Your variation

Explain why administrative/manual actions (a manual balance adjustment) especially need auditing, and the risk if they aren't.

## Workplace note

Auditability — immutable, complete audit trails of every money operation and action — is a regulatory and operational necessity for money systems. Being able to prove exactly what happened, when and who did it is essential for compliance, disputes and trust, and designing it in is core financial-engineering work.
