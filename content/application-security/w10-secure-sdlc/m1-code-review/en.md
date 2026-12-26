---
id: m1-code-review
lang: en
title: "Secure code review"
minutes: 150
outcomes:
  - "Review code for security."
  - "Find vulnerabilities by reading code."
  - "Give actionable review feedback."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Find vulnerabilities by reading code

Not all vulnerabilities are caught by tools; skilled security code review finds the ones that aren't. Learn to review code for security — knowing what to look for, reading critically, and giving feedback a developer can act on — by reviewing code with planted vulnerabilities.

## Concept

**Security code review** is reading code specifically for vulnerabilities — and it catches what automated tools miss (logic flaws, subtle access-control gaps, misused crypto, context-dependent issues). The skill is knowing **what to look for** (all the classes you've learned: injection, auth, access control, crypto, secrets) and **where** (trust boundaries, input handling, authorization checks, sensitive operations), reading **critically** (not assuming the code is correct), and giving **actionable feedback** (what's wrong, why it matters, how to fix — constructively, since the developer must act on it). You review code with planted vulnerabilities, finding them by reading and writing review comments a developer could act on.

## Watch it done

Hawa reviews a pull request, reading critically at the trust boundaries and authorization checks. She finds a missing access-control check and a misused crypto call that no scanner flagged, and writes clear, constructive review comments — what, why, how to fix. 'Tools find patterns; review finds the thinking errors,' she says. 'Read critically, know what to look for, and give feedback the developer can act on.'

## Lab

1. Review code with planted/suspected vulnerabilities, looking for the classes you've learned.
2. Find the vulnerabilities by reading critically, especially at trust boundaries and authorization.
3. Write actionable review feedback (what's wrong, why it matters, how to fix).
4. Commit the review.

## Your variation

Find one vulnerability that an automated tool would likely miss and explain why reading the code caught it.

## Workplace note

Security code review finds the vulnerabilities tools can't — logic and context-dependent flaws — and spreads security knowledge through a team. It's a core, respected application-security skill and a daily part of secure development.
