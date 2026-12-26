---
id: m3-reliability-project
lang: en
title: "Project: a reliable payment operation"
minutes: 150
outcomes:
  - "Build a payment operation that is reliable end to end."
  - "Combine idempotency, atomicity and consistency."
  - "Prove it under adverse conditions."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build a payment operation that cannot go wrong

Build a payment/ledger operation that is reliable end to end: idempotent (no double charges), atomic (no partial states), and concurrency-safe (no corrupted balances) — then prove it holds up under the adverse conditions (retries, failures, concurrency) that real systems face. The operation a money system can actually trust.

## Concept

This integrates the week into a **reliable money operation** — the kind a payment system is built from. It combines: **idempotency** (W5.1 — retries don't double-charge), **atomicity** (W5.2 — no partial states), and **concurrency safety** (W5.2 — no corrupted balances), on top of your money library and ledger. The real test is **adversarial**: you simulate the conditions real systems face — duplicate requests, mid-operation failures, concurrent operations — and prove the operation stays correct (exactly-once effect, balanced ledger, correct balances) under all of them. An operation that holds up under retries, failures and concurrency is one a money system can trust; this reliability engineering is what makes financial software actually safe to run with real money (even though you build and test in a safe environment).

## Watch it done

Adama builds the operation and then attacks it: fires duplicate requests (no double charge), kills it mid-operation (clean rollback), runs it concurrently (no corrupted balance) — correct under all of it. 'Idempotent, atomic, concurrency-safe, and proven under adverse conditions,' she says. 'This is an operation a money system can trust. Reliability under failure is not a nice-to-have in payments — it is the job.'

## Lab

1. Build a payment/ledger operation that is idempotent, atomic and concurrency-safe.
2. Simulate adverse conditions: duplicate requests, mid-operation failures, concurrent operations.
3. Prove the operation stays correct under all of them (exactly-once, balanced, correct balances).
4. Commit the operation with its adversarial tests.

## Your variation

Write a short note on what could still go wrong and how you'd detect it (monitoring/alerting) — reliability includes knowing your limits.

## Workplace note

A payment operation that is idempotent, atomic and concurrency-safe — proven under adverse conditions — is one a money system can genuinely trust. Building and proving such reliability is the core engineering that makes financial software safe to run, and a strong demonstration of real competence.
