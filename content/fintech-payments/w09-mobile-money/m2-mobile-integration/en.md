---
id: m2-mobile-integration
lang: en
title: "Integrating mobile money (sandbox)"
minutes: 150
outcomes:
  - "Integrate a mobile-money API (sandbox)."
  - "Handle mobile-money payment flows."
  - "Reconcile mobile-money payments."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build mobile-money payments

Build mobile-money payment handling against a sandbox: integrate a mobile-money provider's API (test/sandbox), handle the payment flow (which differs from cards — often a request-to-pay the customer confirms on their phone), and reconcile the payments into your ledger — so KFL can accept the way its customers actually pay.

## Concept

Integrating **mobile money** (in a provider's **sandbox/test** environment — never real money) follows the patterns you've learned, adapted to its flow. The flow often differs from cards: a common model is **request-to-pay** — your system requests a payment from the customer's mobile-money account, the customer **confirms on their phone** (via USSD prompt or app), and your system is notified of the result (often asynchronously — via a webhook/callback, W4.2). You handle this flow as a **state machine** (W3), record successful payments in your **ledger** (W4) and **reconcile** them (W6). The principles are the same as cards — state, webhooks, ledger, reconciliation — applied to the method your customers use. You build mobile-money payment handling in sandbox, demonstrating you can accept payments the way local customers actually pay.

## Watch it done

Adama integrates a mobile-money sandbox: KFL requests payment, the customer confirms on their phone, a callback reports the result, and a confirmed payment hits the ledger and reconciles. 'Same principles as cards — state machine, callbacks, ledger, reconciliation — applied to a request-to-pay flow,' she says. 'Now KFL can accept the way its customers actually pay. That's what makes the payment system real for this market.'

## Lab

1. Integrate a mobile-money provider's API in sandbox/test (request-to-pay flow).
2. Handle the flow as a state machine; process the confirmation/callback.
3. Record successful payments in your ledger and reconcile them.
4. Commit the integration (sandbox only; no secrets in code) with tests.

## Your variation

Explain how the mobile-money flow differs from a card flow and which of your existing patterns (state machine, webhooks, ledger) still apply.

## Workplace note

Being able to integrate mobile money — the dominant local payment method — is what makes a payment system actually usable for real customers in these markets. Applying the same engineering principles (state, callbacks, ledger, reconciliation) to the method customers use is a directly valuable skill.
