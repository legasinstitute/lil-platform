---
id: m2-build-ledger
lang: en
title: "Build a double-entry ledger"
minutes: 180
outcomes:
  - "Implement a double-entry ledger."
  - "Enforce balance and immutability."
  - "Compute account balances correctly."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build a ledger that cannot lose money

Build a double-entry ledger in code: accounts, balanced transactions that are enforced to balance and are immutable once recorded, and correct balance computation — the core data structure of any financial system, built to be correct by construction.

## Concept

A **ledger** in code holds **accounts** and records **transactions** as balanced entries (W2.1), using your money library (W1). Two properties are critical: **enforced balance** (the ledger rejects any transaction whose debits and credits don't sum to zero — so it's impossible to record money being created or lost) and **immutability** (recorded entries are never edited or deleted — to correct a mistake you record a new, reversing transaction, so the full history is preserved and auditable). **Account balances** are computed from the entries (the sum of movements), always exactly. Built this way, the ledger is **correct by construction** — it literally cannot hold an unbalanced state — which is exactly what a financial system needs. This is the heart of payment and banking systems.

## Watch it done

Adama builds the ledger: it refuses any transaction that doesn't balance, never lets an entry be edited (corrections are new reversing entries), and computes balances exactly from the history. She tries to record an unbalanced transaction and it's rejected. 'The ledger cannot hold a wrong state,' she says. 'Enforced balance, immutable history, exact balances. Correct by construction — that is how you build systems that handle money.'

## Lab

1. Implement a double-entry ledger: accounts and balanced transactions (using your money library).
2. Enforce balance (reject unbalanced transactions) and immutability (corrections are reversing entries, never edits).
3. Compute account balances correctly from the entries.
4. Commit the ledger with tests (incl. rejection of unbalanced transactions, correction via reversal).

## Your variation

Explain why you correct a mistake with a reversing entry rather than editing or deleting the original, and what that preserves.

## Workplace note

A double-entry ledger that enforces balance and immutability is correct by construction — it cannot lose or invent money or lose its history. Building one is the core skill of financial software engineering; it's the data structure banking and payments are built on.
