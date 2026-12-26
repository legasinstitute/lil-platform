---
id: m1-recon-concepts
lang: en
title: "Reconnaissance: information gathering"
minutes: 120
outcomes:
  - "Explain reconnaissance and its value."
  - "Distinguish passive and active recon."
  - "Reason about the attacker's information advantage."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Understand the target before testing

Attacks start with information. Learn reconnaissance — how an attacker (and so a tester) gathers information about a target before touching it — the difference between passive and active recon, and why information is the attacker's first advantage, so defenders understand what they expose.

## Concept

**Reconnaissance** is gathering information about a target to plan testing — the first and often most valuable phase. **Passive recon** gathers information without touching the target (public sources, DNS records, published information — OSINT), so it's invisible. **Active recon** interacts with the target (and so is detectable). The information gathered — systems, technologies, names, exposed services — shapes everything after: you can't test what you don't know is there. The defensive insight is crucial: recon reveals what an organisation **exposes** to the world, so understanding it helps defenders reduce their footprint. In the lab you practise against your own targets; the concepts apply to understanding exposure. A tester's thoroughness in recon often determines the success of the whole test.

## Watch it done

Mustapha explains: 'Attackers spend most of their time gathering information before touching anything. The more they know — your systems, your technologies, what you expose — the easier everything else.' He distinguishes passive (invisible, from public sources) and active (touches the target, detectable). 'For a defender, recon shows what you're giving away for free. Reducing that footprint is real defence.'

## Lab

1. Explain reconnaissance and why it's the first and often most valuable phase.
2. Distinguish passive (OSINT, invisible) and active (interactive, detectable) recon.
3. Explain the defensive value: what recon reveals about an organisation's exposure.
4. Commit the write-up.

## Your variation

Explain why reducing an organisation's exposed information footprint is a cheap, effective defensive measure.

## Workplace note

Understanding reconnaissance — and especially what it reveals about exposure — is foundational for both testing and defence. A tester who recons thoroughly succeeds; a defender who understands recon reduces the free information attackers depend on.
