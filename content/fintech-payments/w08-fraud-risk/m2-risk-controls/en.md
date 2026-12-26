---
id: m2-risk-controls
lang: en
title: "Risk controls: limits, verification and monitoring"
minutes: 150
outcomes:
  - "Implement risk controls."
  - "Apply step-up verification."
  - "Monitor for fraud patterns."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Build the controls that limit risk

Beyond detecting individual fraud, payment systems need risk controls that limit exposure: transaction and velocity limits, step-up verification for risky actions, and monitoring for patterns. Build basic risk controls for KFL that limit how much can go wrong.

## Concept

Risk controls **limit exposure** systematically. **Limits** (per-transaction, daily, velocity) cap how much can be lost or moved in a window — so even a successful fraud or compromise is bounded. **Step-up verification** adds friction only for risky actions (extra confirmation for a large transfer, a new payee, an unusual login) — applying the fraud-vs-friction trade-off precisely, verifying more only when risk is higher. **Monitoring** watches for patterns over time (a spike in failures, a cluster of similar transactions, an account behaving oddly) that individual checks miss, alerting a team to investigate. Together these controls mean problems are **contained and detected** even when individual detection fails — defence in depth for money. You implement basic risk controls (limits, step-up, monitoring) for KFL.

## Watch it done

Adama adds risk controls: sensible transaction and daily limits (so a compromise is bounded), step-up verification for large or unusual actions (friction only where risk is real), and monitoring that alerts on patterns. 'Detection catches individual fraud; controls limit what any fraud can do and catch what detection misses,' she says. 'Limits bound the loss, step-up adds friction precisely, monitoring sees the patterns. Defence in depth, for money.'

## Lab

1. Implement risk limits for KFL (per-transaction, daily, velocity).
2. Add step-up verification for risky actions (large/unusual transactions, new payees).
3. Add monitoring/alerting for fraud patterns over time.
4. Commit the risk controls with tests (a limit enforced; a risky action stepped up).

## Your variation

Explain how limits contain the damage of a compromise even when fraud detection fails to catch it.

## Workplace note

Risk controls — limits, step-up verification, monitoring — limit exposure and catch what individual detection misses, providing defence in depth for money. Building them is a core payment-engineering skill that bounds how much can go wrong when something inevitably does.
