---
id: m3-integration-project
lang: en
title: "Project: a payment integration on KFL's ledger"
minutes: 180
outcomes:
  - "Integrate a provider with your ledger."
  - "Keep records and provider in sync."
  - "Handle the full flow reliably."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Connect payments to your money system

Integrate the payment provider with your ledger and payment flows: when a customer pays for a delivery, charge via the provider (test mode), record the result in your double-entry ledger, and keep the two in sync via webhooks — a real payment integration tied correctly to your money system.

## Concept

This integrates the week with W1-W3: a **real payment integration** wired into your money system. When a customer pays for a KFL delivery, your system: creates a charge via the **provider** (W4.1, test mode), tracks the **payment state** (W3.2), records the outcome in your **double-entry ledger** (W2) when the payment genuinely succeeds (confirmed via **webhook**, W4.2), and keeps your records **in sync** with the provider (your ledger reflects what actually happened at the provider). The key correctness property: your internal records (ledger, wallet balances) and the provider's record of the payment agree — money that the provider says moved is recorded in your ledger, and nothing is recorded that didn't happen. This end-to-end integration — provider + state + ledger + webhooks, all consistent — is exactly what a real payment system is, and building it correctly in test mode is a strong, employable demonstration.

## Watch it done

Adama wires it together: a delivery payment charges the provider in test mode, the webhook confirms real success, and only then does a balanced transaction hit the ledger — provider and ledger always agree. 'The provider moved the money; the ledger records it; the webhook keeps them in sync,' she says. 'Internal records matching the provider, exactly — that consistency is the whole game in payments.'

## Lab

1. Integrate the provider (test mode) with your payment state machine and ledger.
2. On genuine success (confirmed via webhook), record a balanced transaction in the ledger.
3. Keep your records in sync with the provider (record what happened, nothing that didn't).
4. Commit the integration with tests (incl. a payment success recorded, a failure not recorded).

## Your variation

Add a check that reconciles your ledger against the provider's record for a payment, and explain why this consistency matters.

## Workplace note

A payment integration correctly tied to a double-entry ledger — provider, state, ledger and webhooks all consistent — is exactly what a real payment system is. Building one in test mode, with internal records always matching the provider, demonstrates genuine payment-engineering competence.
