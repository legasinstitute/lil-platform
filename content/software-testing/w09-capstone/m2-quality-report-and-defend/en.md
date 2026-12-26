---
id: m2-quality-report-and-defend
lang: en
title: "Capstone part 2: quality report and defence"
minutes: 180
outcomes:
  - "Report the portal's quality for a ship decision."
  - "Present the testing done and its evidence."
  - "Defend testing decisions and trade-offs."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Give the ship verdict — and defend it

Finish by doing what a QA lead does: write the portal's **quality report** with a clear ship verdict, present the testing you did and what it found, and defend your decisions the way you would in a review or interview. This turns the suite into a decision and a portfolio centrepiece.

## Concept

Three deliverables:

- **Quality report** (`QUALITY-REPORT.md`): verdict first (ship / ship-with-known-issues / do-not-ship), scope and coverage, results across all levels, open bugs by severity, performance and security headlines, risks, and the recommendation with conditions (week 8).
- **A short presentation / README**: what you tested, the strategy and pyramid shape, how to run each suite, the headline findings, and the live CI status — the first thing a reviewer reads.
- **Defence**: be ready to answer — why this pyramid balance? what did you automate vs not and why? how did you decide severity/priority? what are the biggest risks you could not fully cover? what would you test next with more time? Reviewers care about your judgement and honesty.

The strongest finish is honest: a clear verdict, the evidence behind it, and a frank account of what is and is not covered.

## Watch it done

Patrick writes the quality report (verdict: ship-with-known-issues, conditions listed), a README with the strategy, how to run each suite and the green CI badge, and the headline findings. In a mock review he answers "why only five E2E tests?" (pyramid: cheaper coverage below), "what's the biggest risk?" (payment edge cases, partly covered at API level), "what next?" (more exploratory on pay, contract tests for a new endpoint) — clearly and honestly.

## Lab

1. Write the portal `QUALITY-REPORT.md`: verdict first, coverage, results across levels, open bugs by severity, performance/security headlines, risks, recommendation with conditions.
2. Write a README/presentation: what you tested, the strategy, how to run each suite, headline findings, CI status.
3. Prepare answers to five likely questions (pyramid balance, automate-vs-manual, severity decisions, biggest uncovered risks, what next). Commit.

## Your variation

Write a one-paragraph "if I were the developer" note: the single change to the portal (code or process) that would most improve its quality, and why — showing you think about prevention, not just detection.

## Workplace note

A QA engineer's value peaks when they can give a clear, evidence-backed ship verdict and defend the testing behind it. A strong quality report, a readable presentation of the work, and honest, confident answers about trade-offs are the package that gets a tester trusted with real releases — and hired.
