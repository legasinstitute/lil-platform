---
id: m3-flow-project
lang: en
title: "Project: model KFL's payment flows"
minutes: 150
outcomes:
  - "Model KFL's real payment flows."
  - "Handle all states and edge cases."
  - "Document the flows clearly."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Model the payments KFL actually needs

Model KFL's real payment flows as correct state machines: paying for a delivery (including cash-on-delivery and wallet), refunds, and failures — handling every state and edge case, documented clearly, so KFL could build its payment features on a correct model of how payments really flow.

## Concept

This integrates the week into KFL's **real payment flows** modelled correctly. You model the flows KFL needs: **pay for a delivery** (by wallet — W2, by card, and cash-on-delivery which has its own flow: authorize on order, settle on delivery), **refunds** (full and partial, as proper reversing flows), and **failure handling** (payment fails, delivery can't proceed, etc.). Each is an explicit state machine (W3.2) handling all states and **edge cases** (partial refunds, failed captures, cancellations). You **document** the flows clearly (diagrams + state descriptions) so a team could build from them. This is the design work that precedes building payment features correctly — modelling how money really flows through KFL's business, so the implementation reflects reality and handles the cases that cause real money bugs.

## Watch it done

Adama models KFL's flows: wallet and card delivery payments, cash-on-delivery, full and partial refunds, and failure paths — each a documented state machine handling the edge cases. 'These are the flows KFL actually needs, modelled correctly before a line of the feature is built,' she says. 'Model how money really moves — including the messy cases — and the implementation has a correct map to follow.'

## Lab

1. Model KFL's real payment flows (delivery payment by wallet/card/cash-on-delivery, refunds, failures).
2. Handle all states and edge cases (partial refunds, failed captures, cancellations).
3. Document each flow clearly (diagrams and state descriptions).
4. Commit the modelled flows.

## Your variation

Model one genuinely tricky case (e.g. a partial refund on a cash-on-delivery order) end to end and explain the states.

## Workplace note

Modelling real payment flows correctly — all states, edge cases, documented — is the design work that lets payment features be built right the first time. It's where understanding how money really moves prevents the costly bugs that come from building on a naive model.
