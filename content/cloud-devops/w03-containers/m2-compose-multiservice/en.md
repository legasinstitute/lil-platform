---
id: m2-compose-multiservice
lang: en
title: "Multi-service apps with Docker Compose"
minutes: 150
outcomes:
  - "Define multi-service stacks."
  - "Wire services with networks and volumes."
  - "Manage config and data."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Run a real app's whole stack

Real apps are several services (web + database + cache). Use Docker Compose to define and run a KFL app's full stack with one command: services, a private network between them, persistent volumes for data, and configuration via environment.

## Concept

**Docker Compose** declares a multi-service app in one YAML file and runs it with one command. You define each **service** (from an image or a build), connect them on a **network** (so the web service reaches the database by name), persist data in **volumes** (containers are ephemeral — data must live outside them), and pass **configuration via environment** (never bake secrets into images). This is how you run a realistic local stack, and the conceptual step toward orchestration. Multi-stage Dockerfiles keep images small; Compose keeps the stack reproducible.

## Watch it done

Mohamed writes a compose file: a web service (built from a Dockerfile), a Postgres database (with a named volume), and a cache. One `docker compose up` and the whole stack runs; the web service talks to the database by service name; data survives a restart because it's in a volume. 'One file, the whole app, reproducible,' he says.

## Lab

1. Define a multi-service KFL app in a Docker Compose file (web + database + one more service).
2. Wire them on a network; persist the database with a named volume.
3. Pass configuration via environment (no secrets baked into images).
4. Bring it up with one command; prove data survives a restart. Commit the compose file.

## Your variation

Use a multi-stage Dockerfile for the web service to shrink the image, and note the size difference.

## Workplace note

Being able to define and run a whole application stack reproducibly with one command is a daily DevOps skill. It's also the mental model orchestration scales up — services, networks, volumes, config.
