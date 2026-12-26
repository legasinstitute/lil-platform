---
id: m1-capstone-build
lang: en
title: "Capstone part 1: build KFL's payments service"
minutes: 240
outcomes:
  - "Build a complete, correct payments service."
  - "Integrate ledger, methods, reliability, security and compliance."
  - "Make the money provably correct."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build the whole payments service, correctly

Build a complete payments service for KFL, bringing together the whole course: a correct money foundation and double-entry ledger, wallets, multi-method payments (card test mode, mobile money sandbox, cash-on-delivery), idempotent and consistent processing, reconciliation, security and a compliance-and-audit design — a payments service that is correct, reliable, secure and provably sound.

## Concept

The capstone is the whole discipline in one service. You build KFL's **payments service**: a correct **money foundation** (W1) and **double-entry ledger** (W2); **wallets** (W2); **multi-method payments** — card (test mode), mobile money (sandbox), wallet, cash-on-delivery — unified on the ledger (W3, W4, W9); **idempotent, atomic, concurrency-safe** processing (W5); **reconciliation** proving the money adds up (W6); **security** (tokenization, protected secrets, authorized operations — W7); fraud/risk controls (W8); and **audit trails and compliance capability** (W10). It must be **correct** (money never lost or created), **reliable** (no double charges, correct under failure/concurrency), **secure**, and **provably sound** (reconciliation and audit prove it). You build it as a real, documented service another engineer could run, entirely in safe test/sandbox environments. This is what a real payments service is, and building it to this standard is a powerful demonstration of financial-engineering competence.

## Watch it done

Adama builds the full payments service: money library, ledger, wallets, multi-method payments unified, idempotent and consistent processing, reconciliation, security, audit and compliance capability — correct, reliable, secure, and provably sound, all in safe test environments. 'Every piece of the course, in one service that handles money correctly,' she says. 'Correct, reliable, secure, provable. That's a payments service. Now defend it.'

## Lab

1. Build a complete payments service integrating money foundation, ledger, wallets, multi-method payments, idempotency/consistency, reconciliation, security, fraud/risk and audit/compliance.
2. Ensure correctness (money never lost/created), reliability (no double charges, failure/concurrency-safe), security and provability (reconciliation + audit).
3. Build it as a documented service another engineer could run (safe test/sandbox only; no committed secrets).
4. Commit the full service with tests.

## Your variation

Add a demonstration that the whole system conserves money (a system-wide reconciliation showing nothing unaccounted for) — the ultimate proof of correctness.

## Workplace note

A complete, correct, reliable, secure, provably-sound payments service is the centrepiece that proves you can build real financial software — the combination of correctness, reliability, security and provability that handling money demands. It's the whole discipline, demonstrated in one service, exactly as serious fintech engineering requires.
