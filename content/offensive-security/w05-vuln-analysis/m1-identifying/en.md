---
id: m1-identifying
lang: en
title: "Identifying and assessing vulnerabilities"
minutes: 150
outcomes:
  - "Identify vulnerabilities from discovery."
  - "Assess severity with CVSS."
  - "Prioritise what matters."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Find and rate the weaknesses

Discovery tells you what's there; vulnerability analysis identifies which of it is weak and how much it matters. Learn to identify vulnerabilities from your enumeration (mapping services and versions to known weaknesses), assess their severity with CVSS, and prioritise — the analysis that focuses a test on what counts.

## Concept

**Vulnerability analysis** turns discovery into findings: for each service/version/configuration in your inventory, you **identify** whether known vulnerabilities apply (mapping a precise version to published vulnerabilities/CVEs, recognising misconfigurations and weak settings) using vulnerability databases and, carefully, automated scanners. You then **assess severity** — **CVSS** gives a standard score (based on how exploitable and how impactful) — and **prioritise** by real risk in context (a high-severity vulnerability on an exposed critical system matters more than one on an isolated low-value one). The output is a prioritised list of real, assessed weaknesses. The skill is accuracy (confirming a vulnerability likely applies, filtering scanner false positives) and judgement (what actually matters). This is also exactly what defenders do to prioritise patching.

## Watch it done

Mustapha maps his enumerated services to known vulnerabilities, scores each with CVSS, and prioritises by real risk — this exposed service's high-severity issue first, that isolated one later. He filters a scanner false positive. 'Identify accurately, score with CVSS, prioritise by real risk,' he says. 'This is the same analysis a defender uses to decide what to patch first. Offense and defence meet here.'

## Lab

1. Identify vulnerabilities from your lab enumeration (map services/versions to known weaknesses; note misconfigurations).
2. Assess severity with CVSS; filter likely false positives.
3. Prioritise by real risk in context.
4. Commit the vulnerability analysis.

## Your variation

Explain why CVSS severity isn't the same as real risk, and how context changes prioritisation.

## Workplace note

Vulnerability analysis — accurately identifying weaknesses and prioritising by real risk — focuses a test on what matters and is exactly how defenders prioritise remediation. It's a core skill bridging offense and defence, valued in both.
