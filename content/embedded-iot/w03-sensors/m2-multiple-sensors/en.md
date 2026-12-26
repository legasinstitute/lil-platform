---
id: m2-multiple-sensors
lang: en
title: "Multiple sensors and sensor fusion basics"
minutes: 150
outcomes:
  - "Read multiple sensors together."
  - "Combine sensor data into decisions."
  - "Reason about timing and resources."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Use several senses together

Real devices use several sensors at once and combine their data to make decisions. Learn to read multiple sensors together, combine their readings into meaningful decisions (basic sensor fusion), and manage the timing and limited resources that multiple sensors demand.

## Concept

A capable device reads **multiple sensors** and **combines** them: a decision often depends on several inputs (turn on the fan if it's hot *and* someone's present; a robot avoids obstacles using distance *and* direction). Reading several sensors raises practical issues: **timing** (some sensors are slow to read; you can't block on one and miss others — you schedule reads sensibly), **resources** (limited memory/pins), and **combining** the data into a decision (basic **sensor fusion** — using multiple readings together, which is more robust than any single sensor). You read multiple simulated sensors and combine them into a sensible decision, managing the reads so the device stays responsive. This is the step from a device with one sense to one that perceives its situation from several — the basis of genuinely useful devices.

## Watch it done

Alusine builds a device reading temperature and a motion sensor, combining them: run the fan only when it's hot and someone is present. He schedules the reads so a slow sensor does not stall the loop. 'Real devices perceive from several senses at once and decide from the combination,' he says. 'Combine the readings, manage the timing so nothing blocks, and the device makes good decisions about its actual situation.'

## Lab

1. Read multiple sensors together in the simulator.
2. Combine their readings into a meaningful decision (basic sensor fusion).
3. Manage timing/resources so reading several sensors keeps the device responsive.
4. Commit the program and a note on combining sensors and managing reads.

## Your variation

Explain why combining two sensors can give a more reliable decision than either alone, with an example.

## Workplace note

Reading and combining multiple sensors into decisions — managing timing and resources — is what lets a device perceive its situation and act well. It's the step from a single-sense device to a genuinely capable one, and a core embedded skill.
