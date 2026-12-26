---
id: m3-money-project
lang: en
title: "Project: a robust money library"
minutes: 150
outcomes:
  - "Produce a reusable money library."
  - "Make it correct, safe and tested."
  - "Document its guarantees."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build the library everything else will use

Assemble your work into a robust, reusable money library KFL could build its financial features on: exact representation, safe operations, correct allocation, currency safety, clear rounding — thoroughly tested and documented, because every financial feature will depend on it being correct.

## Concept

This integrates the week into a foundational **money library**: exact integer-minor-unit representation, currency safety (no mixing, every amount carries its currency), safe operations and exact allocation, explicit rounding, and formatting for display. Because everything in a financial system depends on this being correct, it must be **thoroughly tested** (edge cases: zero, negatives, large amounts, allocation remainders, rounding boundaries) and **documented** (its guarantees and how to use it correctly). A solid money library is the bedrock KFL's payments, wallets and ledgers will sit on — build it right and the rest has a trustworthy foundation; build it wrong and every feature inherits the bug. This is the kind of unglamorous, critical infrastructure that distinguishes serious financial engineering.

## Watch it done

Adama packages the money library: exact, currency-safe, safe operations, exact allocation, documented guarantees, and a thorough test suite covering the nasty edge cases. 'Boring and absolutely critical,' she says. 'Every payment, every wallet, every ledger entry depends on this being correct. Get this bedrock right and build with confidence; get it wrong and every feature is built on sand.'

## Lab

1. Assemble a reusable money library (representation, operations, allocation, currency safety, rounding, formatting).
2. Test it thoroughly (edge cases: zero, negatives, large amounts, allocation, rounding boundaries).
3. Document its guarantees and correct usage.
4. Commit the library, tests and documentation.

## Your variation

Add a formatting function for displaying money to users (with the currency) and note why display and storage are separate concerns.

## Workplace note

A robust, tested, documented money library is the bedrock of all financial software — every feature depends on it being correct. Building this unglamorous but critical infrastructure well is exactly what distinguishes serious financial engineering from code that silently loses money.
