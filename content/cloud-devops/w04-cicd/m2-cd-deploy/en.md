---
id: m2-cd-deploy
lang: en
title: "Continuous delivery: build and deploy on merge"
minutes: 150
outcomes:
  - "Build and publish an artifact in CI."
  - "Deploy automatically to an environment."
  - "Use secrets and environments safely."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Ship automatically and safely

Extend CI to CD: when a change merges to main, automatically build the container image, publish it, and deploy it to an environment — using GitHub Actions secrets and environments, never hard-coded credentials.

## Concept

**Continuous delivery** automates the path from merge to running software. The pipeline: on merge to main, build the container image (W3), **publish** it to a registry (tagged with the commit), then **deploy** it to an environment. Credentials for the registry and target are stored as **GitHub Actions secrets** (never in the repo — matching this project's rule) and deploys target named **environments** (staging before production) with protection on the sensitive ones. The goal: every merge can reach production the same safe, repeatable way, so releasing stops being a scary manual event.

## Watch it done

Mohamed's pipeline, on merge, builds and tags the image, pushes it to a registry using a secret, and deploys to a staging environment. Production is a separate environment requiring approval. He merges a change and watches it flow to staging automatically. 'Boring, repeatable releases are the goal,' he says. 'Excitement in deploys means something's wrong.'

## Lab

1. Extend your pipeline to build and publish the container image on merge (tagged by commit).
2. Deploy automatically to a staging environment.
3. Use GitHub Actions secrets for all credentials; protect the production environment with approval.
4. Demonstrate a merge flowing to staging; commit the workflow.

## Your variation

Add a deployment that is easy to roll back (e.g. by image tag) and document the rollback steps — being able to undo a deploy fast is as important as deploying.

## Workplace note

An automated, safe build-and-deploy pipeline turns releasing from a risky manual ritual into a routine, repeatable event. This is the heart of DevOps delivery.
