---
id: m1-k8s-concepts
lang: en
title: "Kubernetes: what it is and why it exists"
minutes: 120
outcomes:
  - "Explain pods, deployments and services."
  - "Reason about desired state and self-healing."
  - "Know when you do and don't need Kubernetes."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Understand orchestration before using it

Kubernetes is powerful and often overused. Build an honest mental model first: pods, deployments and services; how desired-state reconciliation gives self-healing and scaling; and — importantly — when a simpler option is the right call for KFL.

## Concept

**Kubernetes (K8s)** runs containers across machines and keeps them running. Core objects: a **pod** (one or more containers scheduled together), a **deployment** (declares 'I want N replicas of this pod' and maintains it), and a **service** (a stable network endpoint load-balancing across pods). The heart of it is **desired-state reconciliation**: you declare what you want, K8s continuously makes reality match — so crashed pods restart and scaling is a number change. That power costs real complexity, so the senior judgement is knowing when K8s earns its keep versus when Compose or a managed platform is the wiser choice for the team's scale.

## Watch it done

Mohamed draws it: a deployment asks for three replicas; a service load-balances them; he kills a pod and K8s recreates it automatically — self-healing from desired state. Then he's honest: 'For KFL's scale today, this might be overkill. Know the tool, and know when not to reach for it.'

## Lab

1. Write an explainer of pods, deployments and services with a diagram.
2. Explain desired-state reconciliation and how it gives self-healing and scaling.
3. Write an honest 'when to use Kubernetes vs something simpler' section for KFL.
4. Commit the explainer.

## Your variation

Add a short comparison: the same small app on Compose vs Kubernetes — what you gain and what you pay in complexity.

## Workplace note

Engineers who understand orchestration conceptually — and know when it's overkill — make sound architecture decisions. Reaching for Kubernetes by default is a common, expensive mistake; so is fearing it when it's genuinely needed.
