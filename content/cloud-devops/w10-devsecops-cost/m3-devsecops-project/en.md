---
id: m3-devsecops-project
lang: en
title: "Project: a security-and-cost review of the pipeline"
minutes: 150
outcomes:
  - "Audit a pipeline and stack holistically."
  - "Report findings and fixes."
  - "Balance security, cost and reliability."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Review the whole delivery system

Do what a senior engineer does before a system is trusted at scale: a combined security-and-cost review of your KFL pipeline and stack. Find the weaknesses, fix the important ones, and write a report that balances security, cost and reliability with clear recommendations.

## Concept

This integrates the week and much of the course: a holistic review of your delivery system for both **security** (pipeline scanning, least privilege, secrets, hardening, IaC misconfig) and **cost** (waste, right-sizing, attribution), explicitly weighed against **reliability** (the SLOs you set). You rate findings by severity, fix the important ones, and write a report a lead could act on — because these three concerns trade off and a senior engineer manages them together, not in isolation. This review is the kind of document that gets a system approved for real, scaled use.

## Watch it done

Mohamed reviews the whole pipeline and stack: finds an over-privileged role and an unscanned image (security), an over-provisioned environment (cost), rates each, fixes the serious ones, and writes a report balancing the three concerns with prioritised recommendations. 'Security, cost, reliability — you manage them together,' he says. 'That's the senior job.'

## Lab

1. Review your KFL pipeline and stack for security and cost weaknesses.
2. Rate findings by severity; fix the important ones.
3. Write a report balancing security, cost and reliability, with prioritised recommendations.
4. Commit the review, fixes and report.

## Your variation

Add a one-line 'biggest risk and biggest waste' summary at the top — forcing you to identify what matters most, which is what a lead reads first.

## Workplace note

A holistic security-and-cost review that balances the three core operational concerns is senior-level work. Being able to look at a whole delivery system and judge it on security, cost and reliability together is exactly what makes a DevOps engineer trusted with real responsibility.
