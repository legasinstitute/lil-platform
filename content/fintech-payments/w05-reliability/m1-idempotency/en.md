---
id: m1-idempotency
lang: en
title: "Idempotency: never charge twice"
minutes: 150
outcomes:
  - "Explain idempotency and why money needs it."
  - "Implement idempotent operations."
  - "Handle retries safely."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Make operations safe to repeat

The most feared payment bug is the double charge — and it happens whenever an operation is retried without idempotency. Learn idempotency (making an operation safe to repeat), implement it for a payment operation, and handle the retries that networks make inevitable.

## Concept

Networks are unreliable: a request can succeed but the response gets lost, so the client retries — and without protection, that means **charging the customer twice**. **Idempotency** makes an operation safe to repeat: doing it once or many times has the same effect. The standard technique is an **idempotency key** — the client sends a unique key with the request; the server records it, and if a request with the same key arrives again, it returns the original result instead of performing the operation again. This guarantees **exactly-once** effect despite retries. Payment providers require this, and your own money operations need it too (recording a ledger transaction, processing a payment). You implement an idempotent payment/ledger operation with idempotency keys and prove that retrying it doesn't double-charge or double-record.

## Watch it done

Adama shows the nightmare: a lost response, a retry, a double charge. Then she adds an idempotency key — the retry with the same key returns the original result, charges nothing extra. 'Networks guarantee retries will happen,' she says. 'Idempotency keys guarantee a retry does not charge twice. In money systems this is not optional — it is the difference between trust and a scandal.'

## Lab

1. Explain idempotency and why retries make it essential for money operations.
2. Implement an idempotent payment/ledger operation using idempotency keys.
3. Prove a retry with the same key returns the original result (no double charge/record).
4. Commit the implementation with tests simulating retries.

## Your variation

Explain why a double charge is so damaging and why 'just be careful not to retry' is not a real solution.

## Workplace note

Idempotency is essential to payment systems — it's what prevents double charges when networks inevitably cause retries. Implementing it correctly with idempotency keys is a non-negotiable skill for building money operations people can trust.
