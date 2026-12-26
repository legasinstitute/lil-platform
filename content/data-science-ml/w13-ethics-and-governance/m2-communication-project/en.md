---
id: m2-communication-project
lang: en
title: "Project: communicating an ML system"
minutes: 180
outcomes:
  - "Explain an ML system to non-technical stakeholders."
  - "Be honest about capability, uncertainty and risk."
  - "Produce a trustworthy one-pager and talk."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Explain the model to the managers and the drivers

The best model fails if the people who use it misunderstand it. Produce the communication: a plain-language explanation of the late-shipment system for managers and drivers — what it does, how well, where it fails, how to use it, and its limits — honest enough that no one over-trusts or misuses it. Portfolio piece.

## Concept

Communicating ML to non-technical people is a core skill:

- **What it does**, in plain words: "it estimates the chance a shipment will be late, so you can act early" — not jargon.
- **How well, honestly**: "it catches about 7 in 10 late shipments; it also raises some false alarms" — real numbers in plain terms, with the uncertainty.
- **How to use it**: it is a **warning to help judgement**, not an order; when to trust it, when to use your own knowledge; the fallback.
- **Where it fails / limits**: rare routes, new situations, the fairness caveat — so people calibrate trust (counter automation bias).
- **Privacy & recourse**: what data it uses, and how to flag a wrong prediction.

Lead with plain language and honesty; avoid both hype ("AI predicts delays!") and false modesty. A manager and a driver should each come away knowing what to do with it and what not to expect.

## Watch it done

Achieng writes a one-pager and a five-minute talk: what the warning means, that it is right most but not all of the time (with the recall/false-alarm numbers in plain words), that drivers should treat it as a heads-up and still use judgement, where it is unreliable, and how to report a bad call. Drivers leave knowing how to use it; managers know what it can and cannot promise.

## Lab

1. Write a one-page plain-language explainer of the system for a mixed audience (managers + drivers): what it does, how well (honest numbers in plain terms), how to use it, where it fails, privacy and recourse.
2. Prepare a 5-minute talk (slides or notes) conveying the same, without jargon or hype.
3. Have someone non-technical read/hear it and confirm they understand what to do and what not to expect.
4. Commit the explainer and talk notes.

## Your variation

Write the one-sentence version and the one-paragraph version of "how good is it?" — both honest — and note how you would resist a manager who wants you to drop the caveats for a punchier message.

## Workplace note

The ability to explain an ML system honestly — capability, uncertainty, limits, how to use it — to the people who depend on it is what turns a good model into a trusted, correctly-used tool. A data scientist who communicates without hype or jargon, and resists pressure to oversell, is trusted with systems that affect real people.
