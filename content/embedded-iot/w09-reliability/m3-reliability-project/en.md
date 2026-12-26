---
id: m3-reliability-project
lang: en
title: "Project: make a device field-ready"
minutes: 150
outcomes:
  - "Make a device robust for unattended field use."
  - "Combine robustness, watchdog and failsafe."
  - "Prove it survives adverse conditions."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Make a device ready for the real world

Take one of your devices and make it field-ready: robust firmware, a watchdog, failsafe behaviour, and handling of the adverse conditions a device faces unattended (sensor failures, network drops, power issues) — then prove it survives them. A device ready to be deployed and left to run.

## Concept

This integrates the week into a **field-ready device** — one you could deploy unattended and trust to keep running. You take a device (e.g. your connected sensor node) and harden it: **robust firmware** (W9.1 — handles errors, validates data, recovers), a **watchdog** (W9.2 — recovers from hangs), **failsafe** behaviour (W9.2 — fails safely), and handling of the **adverse conditions** real deployment brings (sensor failures, network drops, bad data, power glitches). Then — the proof — you **test it against those conditions** (simulate the failures) and show it keeps running or recovers and fails safely throughout. A field-ready device is the real deliverable of embedded reliability: not one that works on the bench, but one that survives the real world unattended. Building and proving one demonstrates the reliability engineering that makes embedded/IoT devices actually dependable in deployment.

## Watch it done

Alusine makes his sensor node field-ready: robust firmware, watchdog, failsafe outputs, and handling for sensor failures, network drops and bad data. Then he throws all of it at the device in the simulator — failing sensors, dropping the network, feeding garbage — and it keeps running, recovers from a hang, and fails safely. 'Bench-working is easy,' he says. 'Field-ready — surviving everything the real world throws, unattended — is the real deliverable. Now I would trust this device out there.'

## Lab

1. Take a device and make it field-ready: robust firmware + watchdog + failsafe + adverse-condition handling.
2. Handle the realities of unattended deployment (sensor failures, network drops, bad data, power glitches).
3. Prove it: test against those conditions and show it keeps running/recovers/fails safely.
4. Commit the field-ready device and the adverse-condition test results.

## Your variation

List the failure conditions you tested and, for each, how the device survived it — the evidence that it's field-ready.

## Workplace note

A field-ready device — robust, watchdog-protected, failsafe, and proven against adverse conditions — is the real deliverable of embedded reliability. A device that survives the real world unattended, not just works on the bench, is what dependable embedded/IoT engineering produces.
