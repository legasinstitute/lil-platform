---
id: m3-surface-project
lang: en
title: "Project: a security assessment of a practice app"
minutes: 150
outcomes:
  - "Assess an app against the Top 10."
  - "Identify and prioritise weaknesses."
  - "Report findings defensively."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Assess an app like a defender

Assess a deliberately-vulnerable practice app (one built for learning, which you control) against the OWASP Top 10: identify its weaknesses, rate them by severity, and report them the way a security engineer reports findings to the team that must fix them — clearly, with impact and remediation.

## Concept

This is defensive assessment on a safe target: an intentionally-vulnerable practice app (e.g. OWASP Juice Shop or a similar learning app you run locally — designed for exactly this). You go through it against the Top 10, **identify** weaknesses, **rate** each by severity (impact × likelihood), and — the professional part — write **findings** as a security engineer would: what the weakness is, why it matters, and how to fix it. The emphasis throughout is remediation: the point of finding a weakness is to fix it. You'll spend the rest of the course learning to fix each class properly; here you learn to find and report them responsibly.

## Watch it done

Hawa runs a learning-vulnerable app locally and assesses it: she finds several Top 10 issues, rates them by severity, and writes each as a finding — weakness, impact, fix — the format a dev team can act on. 'We find them to fix them,' she says. 'A finding without a clear remediation is half a job. This is how security helps the team ship safer software.'

## Lab

1. Set up a deliberately-vulnerable practice app you control (e.g. a learning app run locally).
2. Assess it against the OWASP Top 10; identify weaknesses.
3. Rate each by severity and write findings (weakness, impact, remediation).
4. Commit the assessment report.

## Your variation

Add a one-line 'if we fix only three things, fix these' summary — the triage a team needs most.

## Workplace note

Assessing an app against the Top 10 and reporting findings with clear remediation is core defensive security work. It's how security engineers help teams find and fix weaknesses before attackers do — the whole purpose of the discipline.
