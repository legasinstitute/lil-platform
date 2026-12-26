---
id: m1-responsible
lang: en
title: "Hallucination, disclosure and human-in-the-loop"
minutes: 120
outcomes:
  - "Design for honest failure."
  - "Decide what to disclose to users."
  - "Place humans where they matter."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Make the system trustworthy by design

A capable, secure assistant can still harm people if it's deployed carelessly. Design the responsibility layer: how it handles uncertainty, what it discloses to users, and where a human must stay in the loop.

## Concept

Responsible deployment is design, not an afterthought. **Uncertainty**: the assistant should express low confidence and defer rather than guess (you built refusal and 'not covered' — this formalises it). **Disclosure**: users should know they're talking to an AI, that answers may be wrong, and how to reach a human. **Human-in-the-loop**: for consequential actions (refunds, complaints, anything affecting a person's money or rights) the AI drafts and a human approves — it never acts alone. You decide these deliberately and write them down, because 'we'll be careful' is not a control.

## Watch it done

Fatima writes the responsibility design: the assistant discloses it's an AI and offers a human handoff; it defers on low-confidence answers; and refunds or complaints are always drafted-for-human-approval, never auto-sent. 'Capable is not the same as allowed-to-act,' she says. 'We decide where a human stands, and we write it down.'

## Lab

1. Define how the assistant handles uncertainty (defer/escalate rather than guess).
2. Decide the user disclosures (AI identity, fallibility, human route) and where they appear.
3. Map which actions require human approval and why.
4. Write this as a short responsibility design; commit it.

## Your variation

Add a line on accessibility and plain language — a support assistant must be usable and clear for everyone, including non-native speakers and people with disabilities.

## Workplace note

Designing uncertainty-handling, disclosure and human oversight up front is what makes an AI system safe to put in front of real people. It's also increasingly a legal expectation, not just good practice.
