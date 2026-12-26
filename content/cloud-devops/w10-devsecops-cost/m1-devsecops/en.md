---
id: m1-devsecops
lang: en
title: "DevSecOps: security built into the pipeline"
minutes: 150
outcomes:
  - "Add security scanning to CI/CD."
  - "Apply least privilege across the stack."
  - "Shift security left."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build security into delivery

Security can't be a final gate; it must be built in. Add security to your KFL pipeline and stack: dependency and image scanning in CI, least-privilege everywhere, and a hardening pass — so vulnerabilities are caught early and the blast radius of any compromise is small.

## Concept

**DevSecOps** means security is part of delivery, not bolted on at the end ('shift left'). In the pipeline: scan **dependencies** (known-vulnerable libraries), scan **container images** (W3's Trivy), and scan **IaC** (misconfigurations in Terraform) — on every change, failing the build on serious findings. Across the stack: **least privilege** (every service, credential and role has the minimum access it needs), so a compromise of one thing doesn't cascade. Plus the basics you've built: secrets never in code (W6), protected main (W2). Security becomes continuous and automatic rather than an occasional audit.

## Watch it done

Mohamed adds dependency, image and IaC scanning to the pipeline; a serious CVE now fails the build. He audits the stack for over-broad permissions and tightens them to least privilege. 'Catch it in the pipeline, not in production,' he says, 'and make sure one cracked door doesn't open the whole building.'

## Lab

1. Add dependency, container-image and IaC scanning to your CI/CD pipeline; fail builds on serious findings.
2. Audit the stack for over-broad permissions and apply least privilege.
3. Do a hardening pass (non-root, minimal images, no secrets, locked-down config).
4. Document the security posture; commit the changes.

## Your variation

Introduce a deliberately vulnerable dependency and show the scan catching it and blocking the merge — proof the gate works.

## Workplace note

Building security into the pipeline and stack — scanning continuously and enforcing least privilege — is what makes software safe to ship fast. It's far cheaper and more effective than periodic audits catching problems after release.
