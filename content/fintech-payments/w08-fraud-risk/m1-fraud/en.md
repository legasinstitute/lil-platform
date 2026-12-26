---
id: m1-fraud
lang: en
title: "Understanding and detecting fraud"
minutes: 150
outcomes:
  - "Explain common payment fraud."
  - "Design basic fraud checks."
  - "Balance fraud prevention against user friction."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Catch fraud without blocking good customers

Fraud is a constant reality for payment systems. Learn the common types of payment fraud, how basic fraud detection works (rules and signals), and the central trade-off: catching fraud without blocking legitimate customers, which is where fraud systems live or die.

## Concept

Payment systems face **fraud** constantly: stolen cards, account takeover, friendly fraud (disputing legitimate charges), and more. Basic **detection** uses **signals and rules**: unusual amounts or velocity (many transactions fast), mismatched location/device, known-bad indicators, behaviour that deviates from a customer's norm — combined into a risk assessment that can **allow, review, or block** a transaction. The central challenge is the **trade-off**: too lax and you lose money to fraud; too aggressive and you **block legitimate customers** (false positives), which costs sales and trust and frustrates good users. The best fraud systems minimise fraud *and* friction — using signals smartly, reserving friction (extra verification) for genuinely risky transactions, not everyone. You design basic fraud checks for KFL and reason explicitly about this trade-off.

## Watch it done

Adama designs basic fraud checks: flag unusual velocity, location mismatches, amounts far outside a customer's norm — allow most, review some, block clear fraud. Then the hard part: 'Block too much and you lose good customers and sales; block too little and you lose money to fraud. The whole art is catching fraud without punishing the honest majority. Add friction only where the risk is real.'

## Lab

1. Explain common payment fraud types (stolen cards, account takeover, friendly fraud).
2. Design basic fraud checks for KFL (signals/rules combined into allow/review/block).
3. Reason explicitly about the fraud-vs-friction trade-off.
4. Commit the fraud-check design.

## Your variation

Give an example of a fraud rule that's too aggressive (blocks good customers) and how you'd refine it.

## Workplace note

Understanding fraud and designing checks that balance catching it against not blocking good customers is central to payment systems. The fraud-vs-friction trade-off is where fraud systems succeed or fail, and reasoning about it well is a valued, practical skill.
