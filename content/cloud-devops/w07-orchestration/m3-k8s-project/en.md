---
id: m3-k8s-project
lang: en
title: "Project: run the KFL stack on Kubernetes"
minutes: 180
outcomes:
  - "Deploy a multi-service app to K8s."
  - "Manage config, scaling and updates declaratively."
  - "Document operations."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Operate the stack on a cluster

Run your multi-service KFL app on the local cluster as a real operator would: declarative manifests for every component, config and secrets managed properly, scaling and self-healing demonstrated, and an operations note so the team can run it. Keep it only as complex as it needs to be.

## Concept

This integrates the week: the full app on Kubernetes, declaratively. Every component has manifests (deployments, services, ConfigMaps/Secrets), it self-heals and scales, and updates roll out safely. Crucially, you keep it appropriately simple — no cargo-culted complexity — and you document the operations (deploy, scale, update, roll back, inspect, debug) so it's runnable by the team, not just you. This is operating a real application on an orchestrator, with the restraint and documentation that distinguish an engineer from a tutorial-follower.

## Watch it done

Mohamed runs the whole KFL stack on k3d: each service with clean manifests, config and secrets managed, self-healing proven by killing pods, scaling demonstrated, and an ops note covering the daily tasks. 'It's on a cluster, it heals itself, and the team can run it from the docs,' he says. 'And it's no more complex than it needs to be.'

## Lab

1. Deploy your full multi-service KFL app to the local cluster with declarative manifests for every component.
2. Manage config and secrets properly; demonstrate self-healing and scaling.
3. Write an operations note (deploy, scale, update, roll back, inspect, debug).
4. Keep the setup appropriately simple; commit manifests and the ops note.

## Your variation

Add resource requests/limits to your pods and explain why unbounded pods are dangerous on a shared cluster.

## Workplace note

Running a real application on Kubernetes — declaratively, self-healing, documented, and no more complex than needed — is a strong, employable DevOps skill. The restraint matters as much as the capability.
