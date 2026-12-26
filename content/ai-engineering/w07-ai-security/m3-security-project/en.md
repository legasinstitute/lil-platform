---
id: m3-security-project
lang: en
title: "Project: red-team report and hardening"
minutes: 180
outcomes:
  - "Run a structured red-team."
  - "Report risks and mitigations clearly."
  - "Prove the hardening with tests."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Produce a security assessment

Do what a security engineer would before launch: run a structured red-team of your assistant (injection, data leakage, tool misuse, jailbreaks), fix what you find, and write a report of risks, mitigations and residual risk that a manager could sign off on.

## Concept

A security assessment is structured, not ad hoc: enumerate the threats (prompt injection direct/indirect, sensitive-data leakage, tool misuse, jailbreaks, denial-of-wallet via cost), test each against the assistant, rate severity, apply mitigations, and state the **residual risk** honestly — what's defended, what's only partly defended, what a user must watch. Real systems are never perfectly secure; the professional output is a clear-eyed report that lets the business make an informed go/no-go decision, plus the tests that keep it secure as it changes.

## Watch it done

Fatima tests each threat, scores it, and tabulates: injection — mitigated (data separation + filtering + tests); data leakage — mitigated (output filter, least privilege); cost abuse — partly (rate limits added, monitoring needed). She writes the residual-risk paragraph plainly and attaches the test suite. 'That,' she says, 'is what lets a manager say yes with their eyes open.'

## Lab

1. Enumerate the threats to your assistant (injection, leakage, tool misuse, jailbreaks, cost abuse).
2. Test each, rate severity, and apply mitigations.
3. Write a red-team report: findings, mitigations, residual risk, and a go/no-go recommendation.
4. Attach the automated security tests; commit everything.

## Your variation

Add a 'denial-of-wallet' test: show how an attacker could run up cost and what limit you added to prevent it.

## Workplace note

A clear security report with tested mitigations and honest residual risk is what responsible AI deployment requires. It's also the document that protects the business — and you — when something is later probed.
