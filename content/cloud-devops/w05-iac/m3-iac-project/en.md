---
id: m3-iac-project
lang: en
title: "Project: provision a KFL environment with IaC"
minutes: 180
outcomes:
  - "Provision a complete environment as code."
  - "Make it reproducible and reviewed."
  - "Document and hand it off."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build a real environment from code

Provision a complete environment for a KFL service entirely as code: the service, its network and its dependencies, defined in modular Terraform, reviewed via plan-in-CI, reproducible from scratch, and documented so the team can own and extend it.

## Concept

This integrates the week: a full environment defined as code — nothing created by hand. It uses modules for consistency, is reviewed through plan-in-CI, stores state safely (remote backend, documented), and is reproducible: someone can clone the repo and stand up an identical environment. The documentation explains the architecture, how to plan/apply, and how to tear down. This IaC backbone is what your deployments (W4) target and your monitoring (W8) watches — infrastructure you can trust because it's code.

## Watch it done

Mohamed provisions the whole KFL service environment from Terraform — service, network, dependencies — reviewed via plan-in-CI, state in a remote backend, reproducible from a clean clone. He documents the architecture and the apply/destroy procedure. 'No one clicked anything,' he says. 'If it burned down, we'd rebuild it identically in minutes.'

## Lab

1. Provision a complete KFL service environment entirely in modular Terraform (service, network, dependencies).
2. Review changes via plan-in-CI; store state safely (document the backend).
3. Prove reproducibility: stand it up from a clean clone.
4. Document the architecture and apply/destroy procedure; commit everything (no state/secrets).

## Your variation

Add a destroy-and-recreate test and time it — knowing how fast you can rebuild an environment is real disaster-recovery information.

## Workplace note

A complete environment defined as reviewed, reproducible code is the infrastructure foundation of reliable operations. It means no snowflake servers, no undocumented setup, and fast recovery — the opposite of click-ops fragility.
