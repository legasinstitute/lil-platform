---
id: m3-enum-project
lang: en
title: "Project: enumerate a lab environment"
minutes: 180
outcomes:
  - "Scan and enumerate a lab environment fully."
  - "Build a complete service inventory."
  - "Prioritise for vulnerability analysis."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Map a whole environment

Scan and enumerate your whole lab environment: discover every host and service, enumerate each in detail, and build a complete, organised inventory with the attack surface prioritised — the thorough discovery that sets up the vulnerability-analysis and validation phases of a real test.

## Concept

This integrates the week into the discovery phase's output for a whole environment. You **scan** the lab to find all hosts and services (W4.1), **enumerate** each in detail (W4.2), and build a **complete service inventory**: every reachable service, its version and configuration, organised by host. You then **prioritise** — which services/versions/configurations look most worth investigating in vulnerability analysis (old versions, unusual services, misconfigurations). This thorough, organised, prioritised discovery is what makes the rest of a test efficient and complete: you can't find weaknesses in services you didn't discover. The inventory also has direct defensive value — it's a map of everything the environment exposes, which defenders use to reduce attack surface. You produce it for your lab.

## Watch it done

Mustapha maps the whole lab: every host, every service enumerated in detail, organised into a complete inventory, and prioritised — these three look most promising for analysis. 'Complete discovery first,' he says. 'You can't find a weakness in a service you never discovered. This inventory drives the whole rest of the test — and it's exactly the exposure map a defender needs too.'

## Lab

1. Scan and enumerate the whole lab environment; discover every host and service.
2. Build a complete, organised service inventory (per host: services, versions, configs).
3. Prioritise the attack surface for vulnerability analysis (what's most worth investigating).
4. Commit the inventory and prioritisation.

## Your variation

Deliver the inventory as a defensive 'exposure map' too — what the environment exposes and what should be reduced.

## Workplace note

A complete, prioritised service inventory from thorough scanning and enumeration sets up an efficient, complete test — you can only test what you've discovered. It's also a direct defensive exposure map, making this discovery work valuable from both sides.
