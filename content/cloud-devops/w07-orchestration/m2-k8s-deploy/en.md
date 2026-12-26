---
id: m2-k8s-deploy
lang: en
title: "Deploy to a local Kubernetes cluster"
minutes: 180
outcomes:
  - "Run a local cluster."
  - "Write and apply manifests."
  - "Scale, update and roll back a deployment."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Actually run something on Kubernetes

Make it concrete on a free local cluster (k3d or kind): deploy your containerised KFL service with real manifests, expose it with a service, scale it, do a rolling update, and roll back. Everything runs on your own machine.

## Concept

You learn K8s by running it. A local cluster (**k3d** or **kind**) gives you a real Kubernetes to deploy to for free. You write **manifests** (YAML declaring deployments, services, config) and apply them; scale by changing replicas; do a **rolling update** (K8s replaces pods gradually, keeping the service up) by deploying a new image; and **roll back** to the previous version when something's wrong. Config and secrets come from **ConfigMaps and Secrets** (W6 applied). This is the real operational loop of running on Kubernetes, done locally at no cost.

## Watch it done

Mohamed spins up a k3d cluster, applies his deployment and service manifests, and curls the running service. He scales to three replicas with one change, rolls out a new image (watching pods replace gracefully with no downtime), then rolls back when he simulates a bad release. 'Scale, update, roll back — the daily operations of K8s,' he says.

## Lab

1. Create a local cluster (k3d or kind).
2. Write manifests for your KFL service (deployment + service + config/secret) and apply them.
3. Scale it, perform a rolling update to a new image, and roll back.
4. Confirm no downtime during the update; commit the manifests.

## Your variation

Add a liveness and readiness probe to the deployment and show K8s using them to manage the pods' health — connecting back to your container health checks.

## Workplace note

Being able to deploy, scale, update and roll back a service on Kubernetes — with no downtime — is a sought-after operational skill. Doing it locally means you can practise and prove it for free.
