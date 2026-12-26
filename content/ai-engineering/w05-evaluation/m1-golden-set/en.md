---
id: m1-golden-set
lang: en
title: "Build a golden set and evaluate"
minutes: 150
outcomes:
  - "Create a golden evaluation set."
  - "Score answers against it."
  - "Turn 'it feels good' into a number."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Measure the assistant honestly

You cannot improve what you don't measure. Build a golden set of KFL questions with ideal answers and a scoring method, and produce the first real quality number for your assistant.

## Concept

An AI system with no evaluation is a system you're guessing about. A **golden set** is a curated list of inputs with known-good expected answers (or acceptance criteria). You run the system over it and **score** each output — by exact/keyword match for structured tasks, or by rubric for open answers. The score is a baseline you defend against regressions and improve deliberately. Build the set from real support questions, include hard and edge cases, and keep it in version control like code.

## Watch it done

Fatima writes 30 KFL questions with expected answers and acceptance notes (must cite source, must not promise dates). She runs the assistant and scores each pass/partial/fail against the criteria. The assistant scores 70%. Now every change can be measured against that number instead of argued about.

## Lab

1. Build a golden set of 25-30 KFL questions with expected answers / acceptance criteria, including edge cases.
2. Write a scorer that runs the assistant over the set and records pass/partial/fail per item.
3. Produce an overall score and a breakdown by question type.
4. Commit the golden set and scorer; record the baseline score.

## Your variation

Add a few adversarial items (ambiguous, out-of-scope, trick questions) and track how the assistant handles them separately.

## Workplace note

A golden set turns opinions into evidence. Teams with one improve with confidence and catch regressions; teams without one ship changes on vibes and break things silently.
