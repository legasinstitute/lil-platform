---
id: m2-security-ci
lang: en
title: "Security testing in the pipeline"
minutes: 150
outcomes:
  - "Add security testing to CI."
  - "Gate on real issues."
  - "Make security continuous."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make security testing continuous

Security testing done once is security testing that decays. Add automated security testing to a CI pipeline — SAST, dependency scanning, secret scanning — so every change is checked, and gate on serious findings, without drowning developers in noise.

## Concept

Security becomes reliable when it's **continuous and automated in CI** (DevSecOps, applied to app security). You wire in **SAST**, **dependency scanning** (W7), and **secret scanning** to run on every change, and **gate** the pipeline on genuinely serious findings (fail the build) while not blocking on noise — because a pipeline that cries wolf gets ignored or disabled. The balance matters: catch real vulnerabilities before they merge, but keep the signal high so developers trust and keep the checks. You add security testing to a pipeline and tune the gating. This connects your app-security knowledge to the delivery pipeline, making secure code the default.

## Watch it done

Hawa adds SAST, dependency scanning and secret scanning to the CI pipeline, gating on high-severity findings and known-vulnerable dependencies while letting low-noise findings through as warnings. She pushes a change with a planted vulnerability — the pipeline blocks it. 'Security on every change, gated on what's serious,' she says. 'High signal, or developers turn it off. That balance is the skill.'

## Lab

1. Add SAST, dependency scanning and secret scanning to a CI pipeline.
2. Gate the build on genuinely serious findings; keep noise as non-blocking warnings.
3. Prove it: push a change with a planted vulnerability and show the pipeline blocking it.
4. Commit the pipeline config and a note on the gating balance.

## Your variation

Explain why a noisy security gate that blocks on false positives is worse than a well-tuned one that developers actually trust.

## Workplace note

Continuous, well-tuned security testing in CI makes secure code the default and catches vulnerabilities before they ship. Getting the gating balance right — high signal, trusted by developers — is what makes security testing stick instead of getting disabled.
