---
id: m3-config-project
lang: en
title: "Project: config and secrets for a deployable service"
minutes: 150
outcomes:
  - "Combine config and secrets cleanly."
  - "Make a service deployable across environments."
  - "Document the whole setup."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make the service truly deployable

Bring config and secrets together on your containerised service: clean per-environment configuration, safe secrets injection, documented everything, so the one image deploys to staging and production correctly and securely. This completes the service your pipeline and cluster will run.

## Concept

This integrates W3 (containers), W4 (pipeline), W5 (IaC) and W6: the service is one reproducible image whose behaviour per environment is set entirely by injected config and secrets — no rebuilds, no baked-in settings, no secrets anywhere they shouldn't be. It's documented so anyone can deploy it to a new environment correctly. This is what 'deployable' actually means in production: the same artifact, configured and secured per environment, understood by the team. It's the service your capstone ships.

## Watch it done

Mohamed finalises the service: one image, environment-specific config injected, secrets from the store, a documented config/secrets inventory, proven to deploy correctly to staging and production. 'This is a service you can actually run in production,' he says. 'Configured right, secured right, documented right.'

## Lab

1. Combine clean config and safe secrets on your containerised service.
2. Prove the one image deploys correctly to staging and production via config/secrets alone.
3. Document a complete config and secrets inventory (meanings, where real values live).
4. Commit the deployable, documented service.

## Your variation

Add a pre-deploy check that verifies all required config and secrets are present for the target environment before deploying — catching misconfiguration before it causes an incident.

## Workplace note

A service that deploys across environments from one image via clean config and safe secrets, fully documented, is genuinely production-ready. This is the standard that lets a team run software reliably and securely.
