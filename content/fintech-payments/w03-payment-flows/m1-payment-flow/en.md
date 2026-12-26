---
id: m1-payment-flow
lang: en
title: "How payments actually work: authorization, capture, settlement"
minutes: 150
outcomes:
  - "Explain the payment lifecycle."
  - "Distinguish authorization, capture and settlement."
  - "Reason about the parties involved."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Understand what happens when someone pays

A card payment isn't instant magic — it's a multi-step flow involving several parties over time. Learn how payments actually work: authorization, capture and settlement, the parties involved (merchant, processor, networks, banks), and why the distinction matters for building correct systems.

## Concept

A card payment has distinct stages: **authorization** (checking the card is valid and funds are available, and holding them — but no money moves yet), **capture** (actually requesting the money, often later — e.g. when goods ship), and **settlement** (the money actually moving between banks, days later). Several **parties** are involved: the merchant, a payment **processor/gateway**, the card **networks**, and the customer's and merchant's **banks**. Why it matters for builders: these stages mean a payment has states over time (authorized but not captured, captured but not settled), money isn't instant, and things can fail or reverse at each stage — so your system must model the lifecycle correctly, not assume 'paid = done'. Understanding this (and the equivalents for other methods like mobile money) is essential to building payment systems that reflect reality.

## Watch it done

Adama walks a card payment: authorization (funds held, nothing moved), capture when the delivery ships (money requested), settlement days later (money actually moves between banks). 'Paid is not a single instant,' she says. 'It's a lifecycle with states, parties and delays, and failures at each step. Build your system to model that reality, not a fantasy where payment is instant and final.'

## Lab

1. Explain the payment lifecycle: authorization, capture, settlement.
2. Describe the parties involved (merchant, processor/gateway, networks, banks).
3. Explain why the stages matter for building a correct payment system (states, timing, failures).
4. Commit the write-up (a payment flow diagram helps).

## Your variation

Explain the difference between authorization and capture with a real example (e.g. holding funds when an order is placed, capturing when it ships).

## Workplace note

Understanding how payments actually work — the lifecycle, parties and timing — is essential to building payment systems that model reality. Treating 'paid' as a single instant event is a common, costly mistake; understanding the real flow is what lets you build correctly.
