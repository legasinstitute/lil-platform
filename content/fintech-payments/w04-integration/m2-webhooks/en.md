---
id: m2-webhooks
lang: en
title: "Webhooks: handling asynchronous payment events"
minutes: 150
outcomes:
  - "Receive and verify webhooks."
  - "Handle asynchronous payment events."
  - "Make event handling reliable."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Handle events that arrive later

Payment results often arrive asynchronously, via webhooks — the provider calling your server when something happens (a payment succeeded, failed, was disputed). Learn to receive webhooks, verify they're genuine, and handle these events reliably, because missing or mishandling them means your system's view of money goes wrong.

## Concept

Many payment events are **asynchronous**: the provider notifies your server via a **webhook** (an HTTP call to your endpoint) when a payment succeeds, fails, settles, or is disputed — sometimes well after the initial request. Handling them correctly is essential, and has traps: you must **verify** each webhook is genuinely from the provider (using the signature it sends — otherwise anyone could fake 'payment succeeded'), handle events **reliably** (they can arrive out of order, more than once, or be retried — so processing must be idempotent, which W5 covers), and update your system's state from them (the webhook is often the authoritative word that a payment really succeeded). Missing or mishandling webhooks means your records disagree with reality — you think someone paid when they didn't, or vice versa. You build a verified, reliable webhook handler in test mode.

## Watch it done

Adama builds the webhook handler: it verifies the provider's signature (rejecting anything unsigned — or anyone could fake a payment), and updates the payment state from the event. She shows a spoofed webhook being rejected. 'The webhook is often the real word that money moved,' she says. 'Verify it is genuine, handle it reliably, and keep your records matching reality. Ignore webhooks and your system lives in a fantasy.'

## Lab

1. Build a webhook endpoint that receives payment events from the provider (test mode).
2. Verify each webhook is genuine (signature verification); reject unverified ones.
3. Update payment state from events; handle out-of-order/duplicate delivery safely.
4. Commit the webhook handler with tests (incl. rejecting a spoofed/unsigned webhook).

## Your variation

Explain why you must verify webhook signatures, with an example of what an attacker could do to an unverified endpoint.

## Workplace note

Reliable, verified webhook handling is essential to payment systems — webhooks are often the authoritative word that money moved. Mishandling them (not verifying, not handling retries) makes your records disagree with reality, which in a money system is a serious bug.
