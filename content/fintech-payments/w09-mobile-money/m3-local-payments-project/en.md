---
id: m3-local-payments-project
lang: en
title: "Project: multi-method payments for KFL"
minutes: 180
outcomes:
  - "Support multiple payment methods."
  - "Unify them on your ledger."
  - "Serve all of KFL's customers."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Let KFL's customers pay however they can

Build multi-method payment support for KFL: card (test mode), mobile money (sandbox), wallet and cash-on-delivery, all unified on your single ledger and reconciliation — so every KFL customer can pay the way they're able to, and the money is tracked correctly regardless of method.

## Concept

This integrates the course into **multi-method payments** — how a real payment system serves a whole customer base. KFL's customers pay in different ways: **card** (W4, test mode), **mobile money** (W9.2, sandbox), **wallet** (W2), and **cash-on-delivery** (W3). You unify them: whatever the method, a successful payment results in a correctly-recorded transaction in your **single double-entry ledger**, reconciled (W6), with consistent handling of state, reliability and security. The value is **inclusivity and correctness**: every customer can pay the way they're able to (which, locally, means mobile money for most), and the business has one correct, unified view of its money regardless of how it came in. This multi-method, ledger-unified design is what a real, inclusive payment system looks like — and building it demonstrates you can serve a real, diverse customer base correctly.

## Watch it done

Adama unifies the methods: card, mobile money, wallet and cash-on-delivery all flow into the one ledger, each a correct transaction, all reconciled. 'However a customer pays — and here that's mostly mobile money — the money lands correctly in one ledger,' she says. 'Inclusive for every customer, correct for the business. One unified view of the money, many ways in. That's a real payment system for a real market.'

## Lab

1. Build multi-method payment support (card test mode, mobile money sandbox, wallet, cash-on-delivery).
2. Unify them: every successful payment is a correct transaction in your single ledger, reconciled.
3. Handle state, reliability and security consistently across methods.
4. Commit the multi-method payment system with tests across methods.

## Your variation

Explain why unifying all methods on one ledger (rather than separate silos) gives the business a single correct view of its money.

## Workplace note

Multi-method payments unified on one ledger — serving every customer the way they can pay while keeping the money correct — is what a real, inclusive payment system looks like. Building it demonstrates you can serve a diverse, real customer base correctly, which is exactly what matters in these markets.
