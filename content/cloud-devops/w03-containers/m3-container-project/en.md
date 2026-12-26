---
id: m3-container-project
lang: en
title: "Project: containerise a real multi-service application"
minutes: 180
outcomes:
  - "Containerise a full app for deployment."
  - "Make images small, secure and reproducible."
  - "Document how to run it."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Deliver a deployable container stack

Containerise a complete KFL application for deployment: small, reproducible, security-minded images; a Compose stack that runs it all; health checks; and documentation so anyone can build and run it. This is the artifact your CI/CD and orchestration weeks will deploy.

## Concept

A production-minded container deliverable: images are **small** (multi-stage builds, slim bases), **reproducible** (pinned versions), and **security-minded** (run as a non-root user, no secrets inside, minimal attack surface). The Compose stack defines the whole app with **health checks** so orchestration and monitoring know when a service is actually ready. And it's documented so the pipeline — and a human — can build and run it the same way every time. This is the deployable unit the rest of the course operates on.

## Watch it done

Mohamed finalises the stack: multi-stage images under a tenth of the naive size, running as non-root, with health checks on each service and a README covering build and run. He hands it off: 'This is what CI builds, what the cluster runs, and what monitoring watches. Get it right here and the rest is smooth.'

## Lab

1. Containerise a complete multi-service app: small, pinned, non-root, no secrets inside.
2. Add health checks to each service in the Compose stack.
3. Write a README covering build, run, config and health.
4. Commit the full container stack as a deployable artifact.

## Your variation

Add an image-size and a basic vulnerability scan (e.g. with Trivy) and record the results — a preview of DevSecOps.

## Workplace note

A small, secure, reproducible, documented container stack with health checks is a genuinely deployable artifact. It's the thing everything downstream depends on — build it to this standard and your pipelines and clusters behave.
