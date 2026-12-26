---
id: m1-config
lang: en
title: "Configuration: twelve-factor and per-environment settings"
minutes: 120
outcomes:
  - "Separate config from code."
  - "Manage per-environment configuration."
  - "Avoid configuration drift."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Configure apps the right way

Hard-coded settings and 'change it on the server' cause outages. Apply twelve-factor configuration to a KFL app: all settings come from the environment, differ cleanly per environment, and are documented — no config baked into the code or edited live.

## Concept

**Config separate from code** (Twelve-Factor): anything that differs between environments (URLs, feature flags, resource sizes — and, separately, secrets) comes from the **environment**, not the codebase. This lets the same build run anywhere by changing config, keeps environments consistent, and prevents the classic outage of someone editing a live config and causing drift nobody can reproduce. You provide config explicitly (env files per environment, kept out of the image) and document every setting so the app is understandable and portable.

## Watch it done

Mohamed moves every setting out of a KFL app's code into environment config, with a documented `.env.example` listing every variable and its meaning. The same image now runs in staging and production purely by changing config. He shows that nothing differs between environments except declared config. 'One build, many environments, zero drift,' he says.

## Lab

1. Move all settings in a KFL app out of code and into environment configuration.
2. Provide clean per-environment config (kept out of the image/repo where sensitive).
3. Document every setting (an .env.example with meanings).
4. Prove the same build runs in two environments by config alone; commit the config structure.

## Your variation

Add validation that the app refuses to start if a required config value is missing — failing fast beats running misconfigured.

## Workplace note

Clean, environment-based, documented configuration lets the same artifact run anywhere and eliminates drift. It's a quiet practice that prevents a surprising number of production incidents.
