---
id: m1-money-representation
lang: en
title: "Representing money correctly (never floats)"
minutes: 120
outcomes:
  - "Explain why floats are wrong for money."
  - "Represent money as integer minor units."
  - "Handle currency and precision."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Get the most basic thing right

The first rule of financial software: never represent money as a floating-point number. Learn why floats corrupt money, how to represent it correctly (integer minor units with an explicit currency), and build a money type that's exact — the foundation everything else rests on.

## Concept

Floating-point numbers can't represent most decimal fractions exactly (0.1 + 0.2 is not 0.3), so using them for money causes rounding errors that, in a financial system, mean lost or invented money — unacceptable and the classic beginner catastrophe. The correct representation is **integer minor units** (store amounts in the smallest unit — cents, or the local equivalent — as integers, so 10.50 is 1050), always paired with an **explicit currency** (an amount with no currency is meaningless and mixing currencies silently is a serious bug). You also handle **precision and rounding** explicitly and consistently (when you must divide, the rounding rule is a deliberate decision). A correct money type — exact, currency-aware, with defined rounding — is the foundation of all financial software; getting it wrong corrupts everything above it.

## Watch it done

Adama shows the bug: adding monetary floats and watching the total drift by a fraction of a cent — then multiplied across millions of transactions. She rebuilds it with integer minor units and an explicit currency: exact, always. 'Money is never a float,' she says. 'Store minor units as integers, always with a currency, and decide your rounding. This is the first thing, and the thing people get wrong.'

## Lab

1. Demonstrate why floats corrupt money (show a rounding error).
2. Build a money representation using integer minor units with an explicit currency.
3. Handle rounding explicitly and consistently.
4. Commit the money type with tests proving exactness.

## Your variation

Show what goes wrong if you mix two currencies in one operation, and how your type prevents it.

## Workplace note

Representing money correctly — integer minor units, explicit currency, defined rounding — is the non-negotiable foundation of all financial software. Getting it wrong corrupts every calculation above it; getting it right is the first mark of someone who can build money systems.
