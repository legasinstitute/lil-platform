---
id: m2-scanners
lang: en
title: "Vulnerability scanners and their limits"
minutes: 120
outcomes:
  - "Use a vulnerability scanner."
  - "Triage scanner output."
  - "Know what scanners miss."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Use scanners well, trust them carefully

Vulnerability scanners automate finding known issues — but their output needs careful triage, and they miss whole classes of problems. Learn to run a scanner against your lab, triage the results (real vs false positive, by priority), and understand what scanners can't find, so you use them well without over-relying on them.

## Concept

A **vulnerability scanner** automatically checks a target against a database of known issues — fast and broad, but imperfect. The essential skills: **triage** the output (scanners produce **false positives** and noise; you confirm which findings are real and prioritise by actual risk — reusing W5.1's analysis) and know the **limits** (scanners find known, signatured issues but miss logic flaws, chained vulnerabilities, business-logic problems, and anything novel or context-dependent — which is why human testing exists). Over-relying on a scanner gives false confidence (a clean scan isn't a secure system). You run a scanner against your **lab**, triage its output, and articulate what it caught and what it would miss. Defenders use scanners the same way — as one input, carefully triaged, not the whole picture.

## Watch it done

Mustapha runs a scanner on a lab target: a list of findings, some real, some false positives, some low-priority noise. He triages — confirming the real ones, dismissing the rest — and names what the scanner can't see (the logic flaw he'd find by hand). 'Scanners are fast and broad but dumb,' he says. 'Triage everything, and never mistake a clean scan for a secure system. They're one input, not the answer.'

## Lab

1. Run a vulnerability scanner against a lab target.
2. Triage the output: confirm real findings, dismiss false positives, prioritise.
3. Articulate what the scanner found and what it would miss (logic flaws, chains, novel issues).
4. Commit the triaged results and limits analysis.

## Your variation

Explain why a clean vulnerability scan does not mean a system is secure, with an example of something a scanner misses.

## Workplace note

Using vulnerability scanners well — triaging their output and knowing their limits — is essential for both testers and defenders. Scanners are powerful but produce noise and miss whole classes of issues; over-relying on them is a common, dangerous mistake.
