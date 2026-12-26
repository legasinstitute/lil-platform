---
id: m3-cicd-project
lang: en
title: "Project: a full CI/CD pipeline for a KFL service"
minutes: 180
outcomes:
  - "Assemble a complete pipeline."
  - "Add quality and security gates."
  - "Make it reliable and documented."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build the pipeline end to end

Build a complete, production-shaped CI/CD pipeline for a KFL service: lint, test, security scan, build, publish, deploy to staging, promote to production with approval — reliable, fast, and documented so the team owns it.

## Concept

This integrates W2-W4 into one pipeline a team could actually rely on: quality gates (lint, test), a **security gate** (dependency and image scan — DevSecOps), build and publish, then deploy-to-staging and **promote-to-production** with approval. It must be reliable (no flaky steps), reasonably fast (caching, parallelism), and documented (what each stage does, how to roll back, what to do when it fails). This pipeline is the delivery backbone your orchestration, observability and capstone work plug into.

## Watch it done

Mohamed assembles the full pipeline: on PR it lints, tests and scans; on merge it builds, publishes, and deploys to staging; a manual approval promotes the exact same image to production. He documents each stage and the rollback. 'This is how a real team ships,' he says. 'Fast, gated, reversible, and understood by everyone.'

## Lab

1. Assemble a full pipeline: lint + test + security scan on PR; build + publish + deploy-to-staging on merge; promote-to-production with approval.
2. Make it reliable and reasonably fast (caching, parallel jobs).
3. Document every stage, the rollback, and the failure runbook.
4. Demonstrate a change flowing from PR to production; commit everything.

## Your variation

Promote the *same* image from staging to production (don't rebuild) and explain why building once and promoting is safer than rebuilding per environment.

## Workplace note

A complete, reliable, documented CI/CD pipeline with quality and security gates is the delivery engine of a modern team. Owning one end to end is a core DevOps competency employers hire for.
