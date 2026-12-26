---
id: m2-terraform-modules
lang: en
title: "Reusable, safe infrastructure: modules and workspaces"
minutes: 150
outcomes:
  - "Structure Terraform with modules."
  - "Manage multiple environments."
  - "Review infra changes safely."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make infrastructure reusable and reviewable

Copy-pasted Terraform rots. Structure it properly: factor shared infrastructure into modules, manage staging and production separately, and run infra changes through plan-in-CI so they're reviewed like code before apply.

## Concept

Real IaC is organised like real code. **Modules** package reusable infrastructure (a 'service' module you instantiate for each service) — DRY and consistent. **Multiple environments** (staging, production) share modules but differ in variables, so staging genuinely mirrors production. And infra changes should be **reviewed**: run `terraform plan` in CI on a PR so the diff is visible to reviewers before anyone applies — infrastructure changes are at least as risky as code changes and deserve the same gate. This is how teams manage infra at scale without fear.

## Watch it done

Mohamed factors a service into a reusable module and instantiates it for staging and production with different variables. He wires a CI job to post the `terraform plan` on each PR, so a reviewer sees exactly what the change will do to infrastructure before approving. 'Infra changes get reviewed like any other change,' he says.

## Lab

1. Refactor your Terraform into a reusable module and instantiate it for two environments (staging, production).
2. Keep environments consistent but parameterised by variables.
3. Add a CI job that runs terraform plan on a PR so changes are reviewable.
4. Document the structure; commit it (no state/secrets).

## Your variation

Add a `terraform validate` and format check to CI so malformed or unformatted infra config is caught automatically.

## Workplace note

Modular, environment-aware, review-gated Terraform is how organisations manage infrastructure safely at scale. It brings software-engineering discipline to infrastructure — the core promise of DevOps.
