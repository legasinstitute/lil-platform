---
id: m2-consistency
lang: en
title: "Consistency and avoiding money bugs"
minutes: 150
outcomes:
  - "Keep money operations consistent."
  - "Use transactions/atomicity correctly."
  - "Avoid race conditions and partial failures."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Keep the money correct under failure and concurrency

Money systems must stay correct even when operations fail partway or run concurrently. Learn to keep money operations consistent — using database transactions for atomicity, and handling the race conditions and partial failures that otherwise corrupt balances.

## Concept

Two failure modes corrupt money systems. **Partial failure**: an operation does several steps (debit one account, credit another, record the payment) and fails partway — leaving money half-moved, which is corruption. The fix is **atomicity**: wrap the steps in a **database transaction** so they all happen or none do (a partially-applied money operation is never left behind). **Race conditions**: two operations run concurrently on the same account (two withdrawals at once) and both read the old balance, so both succeed when only one should — letting the balance go wrong (e.g. negative). The fixes are proper **locking/isolation** or atomic conditional updates, so concurrent operations don't corrupt the balance. These — atomicity and concurrency correctness — are the hard, essential problems of money systems. You implement a money operation that's atomic and safe under concurrency, and prove it.

## Watch it done

Adama shows two concurrent withdrawals both passing a balance check and overdrawing an account — a race condition that loses money. She fixes it with proper locking, and wraps the multi-step operation in a transaction so a mid-way failure rolls back cleanly. 'Money must be correct under failure and concurrency,' she says. 'Atomic operations, safe concurrency — these are the hard problems, and they are exactly what separates a real money system from a toy.'

## Lab

1. Make a multi-step money operation atomic (database transaction: all-or-nothing).
2. Handle concurrency safely (locking/isolation or atomic conditional updates) to prevent races.
3. Demonstrate: a partial failure rolls back cleanly; concurrent operations don't corrupt the balance.
4. Commit the implementation with tests (incl. a simulated partial failure and a concurrency race).

## Your variation

Show the bug a race condition causes (e.g. an account overdrawn by two concurrent withdrawals) and how your fix prevents it.

## Workplace note

Keeping money operations consistent under failure and concurrency — via atomicity and proper concurrency control — is among the hardest and most essential skills in financial engineering. These are exactly the problems that separate a correct money system from one that silently corrupts balances.
