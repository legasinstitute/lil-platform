---
id: m3-recon-project
lang: en
title: "Project: a reconciliation system for KFL"
minutes: 150
outcomes:
  - "Build a complete reconciliation system."
  - "Reconcile ledger, provider and wallets."
  - "Make it operable and trustworthy."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Make KFL's money provably correct

Build a complete reconciliation system for KFL: automatically reconcile your ledger against the payment provider's records (and internal consistency like total wallet balances), handle timing, alert on exceptions, and report the money's health — so KFL can trust, and prove, that its money is correct.

## Concept

This integrates the week into a real **reconciliation system** that gives KFL confidence its money is correct. It reconciles across the sources that matter: your **ledger against the provider's** records (external truth), and **internal consistency** (e.g. total wallet balances equal total funds — the invariant from W2). It runs **automatically** (W6.2), handles **timing** gracefully, **alerts** on genuine exceptions, and produces a **health report** (reconciled, discrepancies outstanding, any money unaccounted for). The value is trust and provability: KFL can demonstrate — to itself, auditors, regulators — that the money adds up, and catch problems (bugs, operational errors, fraud) early. A money system without reconciliation is flying blind; with it, correctness is continuously verified. You build it for KFL, demonstrating you can make a money system provably correct, not just hopefully correct.

## Watch it done

Adama builds KFL's reconciliation system: it checks the ledger against the provider and the internal invariants daily, handles timing, alerts on real exceptions, and reports the money's health. 'Now KFL can prove its money is correct, every day, and catch problems early,' she says. 'A money system without reconciliation is flying blind. With it, correctness is continuously verified — that is the difference between hoping and knowing.'

## Lab

1. Build a reconciliation system reconciling the ledger against the provider and internal invariants (e.g. total balances).
2. Automate it; handle timing; alert on genuine exceptions.
3. Produce a money-health report (reconciled, outstanding discrepancies, anything unaccounted for).
4. Commit the reconciliation system with tests.

## Your variation

Add a 'money unaccounted for' metric that would catch any value lost or created, and explain why it's the ultimate check.

## Workplace note

A complete reconciliation system makes a money system provably correct, not just hopefully correct — continuously verifying the money adds up and catching problems early. Building one is what lets an organisation trust, operate and demonstrate the correctness of its financial system, which is the whole point.
