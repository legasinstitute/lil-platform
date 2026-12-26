---
id: m1-docker-basics
lang: en
title: "Containers: images, Dockerfiles, and why they matter"
minutes: 120
outcomes:
  - "Explain containers vs VMs."
  - "Write a Dockerfile and build an image."
  - "Run, inspect and debug a container."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Package an app so it runs anywhere

Containers ended 'works on my machine'. Learn them by doing: take a small app, write a Dockerfile, build an image, run it as a container, and inspect and debug it. Understand what a container actually is.

## Concept

A **container** packages an app with its dependencies so it runs identically anywhere, sharing the host kernel (lighter than a VM, which bundles a whole OS). A **Dockerfile** is the recipe: base image, copy code, install deps, define the start command. You **build** it into an **image** (an immutable artifact) and **run** images as containers. Key skills: writing a correct Dockerfile, building, running with ports and volumes, and debugging (logs, exec into a running container). This is the unit of deployment for modern software.

## Watch it done

Mohamed writes a Dockerfile for a small KFL service, builds the image, runs it with a port mapped, and curls it — working. He execs into the container to inspect it and reads its logs. He explains why the image is reproducible: same image, same behaviour on any host. 'That reproducibility is the whole point,' he says.

## Lab

1. Take a small app and write a Dockerfile for it (base image, deps, code, start command).
2. Build the image and run it as a container with the right port mapping.
3. Debug it: read logs, exec in to inspect, fix one deliberate problem.
4. Commit the Dockerfile and a short note on container vs VM.

## Your variation

Pin your base image to a specific version (not `latest`) and explain why reproducibility depends on it.

## Workplace note

Containerising an app reliably is the core DevOps skill — it's the unit CI/CD builds, orchestration runs, and monitoring watches. Everything downstream assumes you can package software correctly.
