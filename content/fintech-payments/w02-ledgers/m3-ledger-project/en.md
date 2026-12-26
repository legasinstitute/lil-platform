---
id: m3-ledger-project
lang: en
title: "Project: a wallet system on a ledger"
minutes: 180
outcomes:
  - "Build a wallet system on your ledger."
  - "Support real wallet operations."
  - "Keep it correct and auditable."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build KFL wallets that always balance

Build a KFL wallet system on your double-entry ledger: customer wallets that can be topped up, debited for deliveries, refunded and transferred — every operation a balanced ledger transaction, every balance exact and auditable. A real financial feature built correctly on the foundation.

## Concept

This integrates the week into a **wallet system** — a real KFL feature. Each customer has a **wallet account** in your ledger; operations (top-up, payment/debit, refund, transfer between wallets) are recorded as **balanced double-entry transactions** (e.g. a top-up debits a funding source account and credits the wallet). Because it's built on the ledger, every balance is **exact and auditable** (derived from immutable history), money is never lost or created, and you can produce a complete **statement** for any wallet (its transaction history). This is a genuine financial feature — the kind of thing fintechs build — done correctly on the double-entry foundation. The result demonstrates you can build real money-handling features that are correct and auditable by construction, not bolted-on balance fields that drift.

## Watch it done

Adama builds KFL wallets on the ledger: top-ups, delivery payments, refunds and transfers, each a balanced transaction. Every wallet balance is exact, derived from history, and she can print a full statement for any wallet. 'A real feature, correct by construction,' she says. 'No mutable balance field to drift, no money lost — just a ledger. That is how you build wallets a company can trust.'

## Lab

1. Build a wallet system on your ledger: wallet accounts and operations (top-up, debit, refund, transfer).
2. Record every operation as a balanced double-entry transaction.
3. Produce exact balances and a full statement (history) for any wallet.
4. Commit the wallet system with tests.

## Your variation

Add a check that total wallet balances always equal total funds in the system (the ledger must always balance overall) and test it.

## Workplace note

A wallet system built correctly on a double-entry ledger is a real financial feature that's correct and auditable by construction. Building one demonstrates exactly the skill fintechs need: handling real money operations without ever losing or inventing a cent.
