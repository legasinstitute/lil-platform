---
id: m2-capstone-defend
lang: en
title: "Capstone part 2: present and defend your payments service"
minutes: 180
outcomes:
  - "Present a payments service and its correctness."
  - "Defend design, reliability and security decisions."
  - "Reflect on limits and production-readiness."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Prove your payments service is sound

Present your payments service as you would to KFL's leadership and engineers: how it works, how you know the money is correct (the ledger, reconciliation, audit), how it handles reliability and security, the methods it supports, honest limits, and a roadmap — then defend your decisions under questioning, the way a financial engineer must.

## Concept

Financial engineering culminates in standing behind your system's correctness. Prepare a presentation and a short written summary: **how it works** (the architecture — money foundation, ledger, methods), **how you know the money is correct** (double-entry, reconciliation showing conservation, audit trails — the provability), how it handles **reliability** (idempotency, consistency — no double charges, correct under failure) and **security** (tokenization, authorization), the **methods** it serves (and why mobile money matters locally), **honest limits** (what's test/sandbox, what would need more for production — specialist compliance, scale, specific regulatory requirements), and a **roadmap**. Then field hard questions — how you know money is never lost, what happens under a double-request, how it reconciles, what would be needed to go live — the way a financial engineer defending a money system must. This ability to demonstrate correctness and defend the engineering is what makes a financial engineer trusted with money.

## Watch it done

Adama presents: the architecture, and crucially how she *knows* the money is correct — double-entry, reconciliation proving conservation, audit trails. She covers reliability, security, the methods (and why mobile money leads locally), and is honest that it's test/sandbox with specific things needed for production. Under questions she proves money can't be lost and explains the double-request handling. 'Correct, and provably so,' she says. 'That provability is what makes a money system trustworthy.'

## Lab

1. Prepare a presentation and written summary of your payments service for a mixed (technical + leadership) audience.
2. Cover how it works, how you know the money is correct (ledger/reconciliation/audit), reliability, security, methods, honest limits, roadmap.
3. Prepare answers to hard questions (how money is never lost, double-request handling, reconciliation, what production needs).
4. Deliver or record the presentation; commit the summary and materials.

## Your variation

Include a clear 'what would be needed to run this with real money' section — honest about the gap between a correct test-mode service and a production financial system.

## Workplace note

A financial engineer who can build a payments service and then present and defend its correctness — demonstrating provably that money is never lost, explaining reliability and security, honest about production-readiness — is ready to be trusted with money. This is the capstone of the capstone: the service, and the ownership of its correctness.
