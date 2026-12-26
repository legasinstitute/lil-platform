---
id: m1-sca
lang: en
title: "Vulnerable dependencies and software composition analysis"
minutes: 150
outcomes:
  - "Find vulnerable dependencies."
  - "Understand transitive risk."
  - "Update and remediate safely."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Secure the code you didn't write

Most of a modern app is third-party dependencies — and their vulnerabilities become yours. Learn software composition analysis: find known-vulnerable dependencies (direct and transitive), assess the risk, and remediate by updating safely, on a practice app.

## Concept

Modern apps are mostly **dependencies** — and a vulnerability in any of them (including deep **transitive** dependencies you didn't choose directly) is a vulnerability in your app, as major incidents repeatedly show. **Software Composition Analysis (SCA)** tools scan your dependency tree against vulnerability databases and flag known-vulnerable versions. You learn to run SCA, read the results (which vulnerabilities are real risks in your context vs noise), and **remediate**: update to a fixed version, and verify the update didn't break anything. Keeping dependencies current and vulnerability-free is one of the most impactful, and most neglected, security practices.

## Watch it done

Hawa runs an SCA scan on the practice app: several dependencies, including a transitive one nobody chose directly, have known vulnerabilities. She assesses which are real risks, updates to fixed versions, and verifies the app still works. 'Most of your code is other people's,' she says. 'Their vulnerabilities are yours. Scan, assess, update, verify — and do it regularly, because new ones are found constantly.'

## Lab

1. Run software composition analysis on a practice app to find known-vulnerable dependencies (direct and transitive).
2. Assess which flagged vulnerabilities are real risks in context.
3. Remediate by updating to fixed versions; verify the app still works.
4. Commit the remediation and a note on transitive risk.

## Your variation

Explain what a transitive dependency is and why you can be vulnerable through a package you never directly installed.

## Workplace note

Finding and remediating vulnerable dependencies is one of the highest-impact security practices, because so much of any app is third-party code. SCA and safe updating protect against a huge, constantly-growing class of real-world vulnerabilities.
