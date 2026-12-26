---
id: m3-evidence-project
lang: en
title: "Project: an evidence-handling plan for KFL"
minutes: 150
outcomes:
  - "Design an evidence-handling procedure."
  - "Make it defensible and practical."
  - "Document it for responders."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Make KFL's evidence handling sound

Produce an evidence-handling plan KFL could follow when an incident happens: how to identify, preserve, acquire, document and store digital evidence so that it's defensible — the procedure that turns a chaotic incident into a sound investigation.

## Concept

When an incident hits, people panic and destroy evidence (rebooting the machine, deleting files, working on the original). An **evidence-handling plan** prevents that: it specifies how to **identify** what's evidence, **preserve** it (don't alter — and capture volatile data before it's lost, like memory and running state), **acquire** it soundly (verified copies, hashes), **document** it (custody, actions), and **store** it securely. The plan must be **practical** (usable under pressure by a responder who isn't a forensics expert) and **defensible** (producing evidence that holds up). This is the procedure that makes everything downstream possible — without it, the evidence is often ruined before analysis begins.

## Watch it done

Fatmata writes KFL's plan: first responder steps (don't power off without capturing volatile data, don't work on the original), acquisition with hashing, custody logging, secure storage — clear enough for a non-expert to follow in a crisis. 'Most investigations are won or lost in the first hour,' she says. 'A good plan means the evidence survives the panic.'

## Lab

1. Design an evidence-handling plan: identify, preserve (incl. volatile data), acquire, document, store.
2. Make it practical for a non-expert responder under pressure.
3. Ensure it produces defensible evidence (hashing, custody, no alteration of originals).
4. Commit the plan.

## Your variation

Add a 'what NOT to do' first-responder list (don't reboot, don't work on the original, don't install tools on the evidence) — the fastest way to protect evidence.

## Workplace note

A practical, defensible evidence-handling plan is what makes sound investigation possible. It protects the evidence in the chaotic first moments of an incident — when most evidence is accidentally destroyed — which is the highest-leverage thing forensics readiness can do.
