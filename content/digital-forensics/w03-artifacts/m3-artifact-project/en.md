---
id: m3-artifact-project
lang: en
title: "Project: recover and analyse artifacts from an incident"
minutes: 150
outcomes:
  - "Recover and analyse evidence from an image."
  - "Build a picture of what happened."
  - "Report findings with evidence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Turn artifacts into an account

On a practice image from a simulated incident, recover and analyse the artifacts to build a clear, evidence-backed account of what happened: carve recoverable files, interpret artifacts and metadata, corroborate, and report what the evidence shows — and, importantly, what it doesn't.

## Concept

This integrates the week: given a scenario, you work the practice image to answer 'what happened?' from its artifacts. You **carve** recoverable files (W3.1), **analyse artifacts and metadata** (W3.2), **corroborate** across sources, and assemble an **evidence-backed account** of events. Crucially, you distinguish what the evidence **shows** from what it **suggests** or doesn't cover — a good examiner states findings with appropriate confidence and is explicit about gaps and alternative explanations, never overreaching. The report ties each conclusion to the specific artifact that supports it. This disciplined, evidence-grounded, appropriately-cautious analysis is exactly what forensic investigation produces.

## Watch it done

Fatmata works the image: carves a deleted document, ties it via metadata and a log to a sequence of actions, and corroborates. Her report states what the evidence shows, flags one conclusion as 'suggested, not proven' for lack of corroboration, and notes what she couldn't determine. 'State findings with the confidence the evidence supports,' she says. 'Overreaching is how investigations go wrong.'

## Lab

1. On a practice incident image, carve recoverable files and analyse artifacts/metadata.
2. Corroborate across sources to build an evidence-backed account of what happened.
3. Distinguish what the evidence shows from what it suggests; note gaps and alternatives.
4. Report each conclusion tied to its supporting evidence; commit the report.

## Your variation

Add a short 'confidence and limits' section stating how sure you are of each key finding and why.

## Workplace note

Building an evidence-backed, appropriately-cautious account from artifacts — tying each conclusion to its evidence and stating confidence honestly — is the heart of forensic analysis. Overreaching beyond the evidence is the cardinal sin; disciplined, grounded findings are the goal.
