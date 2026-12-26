---
id: m3-supply-project
lang: en
title: "Project: secure a practice app's dependencies and supply chain"
minutes: 150
outcomes:
  - "Secure an app's whole dependency posture."
  - "Automate dependency security."
  - "Document and maintain it."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make dependencies a managed, safe part of the app

Secure the dependency and supply-chain posture of a practice app end to end: no known-vulnerable dependencies, pinned and verified versions, an SBOM, and automated scanning so new vulnerabilities are caught — turning dependencies from an invisible risk into a managed, continuously-defended part of the app.

## Concept

This integrates the week into an ongoing dependency-security posture. You get the app to **no known-vulnerable dependencies** (W7.1), **pin and verify** everything with an **SBOM** (W7.2), and — crucially — **automate** it: dependency scanning in CI (and tools like Dependabot) so **new** vulnerabilities (announced daily) are caught and flagged automatically, not discovered in a breach. You document the posture and the process for responding to a new dependency vulnerability. This turns the biggest, most-neglected part of app security into something continuously managed — which, given how much of any app is dependencies, is one of the most valuable things you can set up.

## Watch it done

Hawa gets the app clean (no known-vulnerable deps), pinned, with an SBOM, and wires automated scanning into CI so any newly-announced vulnerability in a dependency flags immediately. She documents the response process. 'Dependencies are most of the app and the risk never stops growing,' she says. 'Automated, continuous defence is the only way to keep them safe — and now this app has it.'

## Lab

1. Get a practice app to no known-vulnerable dependencies, pinned and verified, with an SBOM.
2. Automate dependency scanning (in CI / with a scanning tool) to catch new vulnerabilities.
3. Document the posture and the process for responding to a new dependency vulnerability.
4. Commit the secured dependency setup and documentation.

## Your variation

Add a short runbook: what to do within 24 hours when a dependency you use is announced vulnerable.

## Workplace note

A continuously-defended dependency and supply-chain posture — clean, pinned, inventoried, automatically scanned — manages one of the largest and fastest-growing sources of real-world vulnerabilities. Setting it up is high-value, modern application-security work.
