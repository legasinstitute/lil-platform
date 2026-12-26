---
id: m3-control-project
lang: en
title: "Project: an automatic control device"
minutes: 180
outcomes:
  - "Build a complete control device."
  - "Sense, decide and actuate with feedback."
  - "Make it robust and tested."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build something that controls itself

Build a complete automatic control device in simulation: it senses, decides, and actuates with feedback to maintain or achieve a goal — like an automatic climate controller, a light-following system, or a simple automated process — robust, responsive and well-tested. A real self-controlling device.

## Concept

This integrates the week into a complete **automatic control device**: combining **sensing** (W3), **control logic with feedback** (W4.2), and **actuation** (W4.1) into a device that **achieves or maintains a goal on its own**. Pick something genuinely useful: an automatic climate controller (hold a temperature), a light-following system (a servo tracks the brightest direction), an automated process (fill to a level, then stop), or similar. It must be **robust** (handle sensor noise, edge cases, and not oscillate or misbehave), **responsive**, and **well-tested** across conditions and disturbances in the simulator. You document how it senses, controls and actuates. The result is a self-controlling device — the full sense-decide-act-with-feedback loop realised — which is the essence of automation and the foundation of robotics, smart devices and industrial control.

## Watch it done

Alusine builds an automatic climate controller: it senses temperature, runs a feedback loop with hysteresis, and drives the actuator to hold the target — robust to noise, tested against disturbances, no oscillation. 'It controls itself toward a goal,' he says. 'Full sense-decide-act-with-feedback, robust and tested. That is automation — the same idea behind robots, smart devices and industrial control, built in the simulator.'

## Lab

1. Build a complete automatic control device (sense + feedback control + actuate toward a goal).
2. Make it robust (handle noise/edge cases, avoid oscillation) and responsive.
3. Test across conditions and disturbances.
4. Commit the device and documentation (how it senses, controls, actuates).

## Your variation

Introduce a disturbance (e.g. a sudden change in the sensed value) and show the device recovering to its goal.

## Workplace note

A complete automatic control device — sensing, deciding and actuating with feedback to achieve a goal, robustly — is the essence of automation and the foundation of robotics and smart systems. Building one that's robust and well-tested demonstrates genuine embedded-control competence.
