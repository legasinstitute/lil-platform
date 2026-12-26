---
id: m1-terraform-basics
lang: en
title: "Infrastructure as Code: declare, don't click"
minutes: 150
outcomes:
  - "Explain IaC and its benefits."
  - "Write and apply Terraform configuration."
  - "Understand state and the plan/apply cycle."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Build infrastructure from code

Clicking in a cloud console is unrepeatable and undocumented. Learn Infrastructure as Code with Terraform: declare infrastructure in config, preview changes with plan, apply them, and understand state. Start with a local/free provider so you can run it for real.

## Concept

**Infrastructure as Code** means your servers, networks and services are defined in version-controlled config, not created by hand. **Terraform** declares the desired state; `terraform plan` shows exactly what will change before anything happens; `terraform apply` makes it so; and **state** is Terraform's record of what it manages (it must be stored safely and never hand-edited). Benefits: infrastructure is reviewable (it's code in a PR), reproducible (destroy and recreate identically), and documented (the code *is* the documentation). You'll use a provider you can run freely (e.g. the Docker provider or a free tier) so the cycle is real, not hypothetical.

## Watch it done

Mohamed writes Terraform to provision a couple of containers/resources via the Docker provider. `terraform plan` shows precisely what it will create; `apply` creates it; he changes the config, plans again (it shows only the diff), and applies. He destroys and recreates it identically. 'Plan-before-apply is the superpower,' he says. 'You never change infra blind.'

## Lab

1. Set up Terraform with a runnable provider (Docker provider or a free tier).
2. Declare some infrastructure in config; run plan, review it, then apply.
3. Change the config and observe plan show only the diff; apply it.
4. Destroy and recreate to prove reproducibility; commit the config (never the state/secrets).

## Your variation

Write a short note on where Terraform state should live for a team (remote backend) and why committing state or secrets is dangerous.

## Workplace note

IaC turns infrastructure into reviewable, reproducible, documented code. The plan/apply discipline — seeing exactly what will change before it changes — prevents a huge class of outages caused by blind manual edits.
