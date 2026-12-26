---
id: m1-capstone-build
lang: en
title: "Capstone part 1: build the full pipeline and platform"
minutes: 240
outcomes:
  - "Integrate the whole course into one system."
  - "Meet delivery, reliability, security and cost standards."
  - "Operate it with monitoring and runbooks."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build the whole delivery system, to standard

Build the complete KFL delivery system: a containerised multi-service app, a full CI/CD pipeline with quality and security gates, infrastructure as code, deployment to an orchestrated environment, observability with SLOs and alerts, and an operations handbook — everything from W1-W10, assembled and operated to standard.

## Concept

The capstone is the whole discipline in one system. Your deliverable: the app containerised to standard (W3); a complete CI/CD pipeline — lint, test, scan, build, publish, deploy, promote (W4) — with secrets handled safely (W6); infrastructure defined as reviewed code (W5); deployment to an orchestrated or containerised environment (W7); full observability with dashboards, SLOs and symptom-based alerts (W8); reliability engineering and an operations handbook with runbooks (W9); and a security-and-cost posture that's been reviewed (W10). It's a real, reproducible, operable delivery system another engineer could run from your documentation. This is DevOps, end to end.

## Watch it done

Mohamed assembles the full system: code to container to pipeline to IaC to orchestrated deploy to monitoring to runbooks, with security and cost reviewed. He deploys a change through the whole pipeline, watches it reach production safely, sees it on the dashboards, and hands over the handbook. 'This is a delivery system,' he says. 'Now operate it, and defend it.'

## Lab

1. Integrate the containerised app, CI/CD pipeline, IaC, orchestrated deployment, observability and operations handbook into one system.
2. Confirm it meets the delivery, reliability, security and cost standards from the course.
3. Deploy a change end to end (commit -> production) safely and observably.
4. Ensure another engineer could run it from your docs; commit and deploy the whole system.

## Your variation

Add one improvement of your own beyond the brief (e.g. progressive delivery/canary, autoscaling, a chaos test) and show its effect.

## Workplace note

A complete, reproducible, operable delivery system — built and run to professional standards of delivery, reliability, security and cost — is a portfolio centrepiece that proves you can do real DevOps, not just use the tools in isolation.
