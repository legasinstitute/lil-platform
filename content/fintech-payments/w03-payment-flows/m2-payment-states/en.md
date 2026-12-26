---
id: m2-payment-states
lang: en
title: "Modelling payment state correctly"
minutes: 150
outcomes:
  - "Model a payment as a state machine."
  - "Handle every state and transition."
  - "Reason about failure and reversal states."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Model payments as the state machine they are

Because a payment moves through stages and can fail or reverse, it's a state machine — and modelling it correctly is what prevents the bugs that cost money. Learn to model a payment as a state machine (pending, authorized, captured, failed, refunded, etc.), handling every state and transition, including failures.

## Concept

A payment's life is a **state machine**: states like **pending → authorized → captured → settled**, plus **failed**, **refunded**, **disputed**, and the transitions between them. Modelling it explicitly — rather than a boolean 'paid' — is what makes a payment system correct: you handle **every** state (what does the rest of the system do when a payment is authorized-but-not-captured? failed after capture?), only allow **valid transitions** (you can't capture a failed payment), and crucially handle **failure and reversal** states (payments fail, get refunded, get disputed — and your system must represent and respond to each). Most payment bugs — double charges, orders shipped on failed payments, lost refunds — come from not modelling the states. You model a KFL payment as an explicit state machine with all transitions.

## Watch it done

Adama models a KFL payment as a state machine: every state, only valid transitions, explicit failure and refund paths. She shows the bug a boolean 'paid' would cause — shipping an order whose capture actually failed. 'A payment is never just paid or not,' she says. 'Model the states and transitions explicitly, handle every failure path, and the money bugs disappear. Skip it and they multiply.'

## Lab

1. Model a KFL payment as an explicit state machine (pending, authorized, captured, failed, refunded, disputed, etc.).
2. Define and enforce valid transitions (reject invalid ones).
3. Handle failure and reversal states explicitly.
4. Commit the state machine with tests (incl. invalid-transition rejection and failure handling).

## Your variation

Show a bug that a naive boolean 'paid' flag would cause and how the state machine prevents it.

## Workplace note

Modelling a payment as an explicit state machine — with all states, valid transitions and failure paths — is what prevents the costly bugs (double charges, lost refunds) that plague naive payment code. It's a core skill for building correct payment systems.
