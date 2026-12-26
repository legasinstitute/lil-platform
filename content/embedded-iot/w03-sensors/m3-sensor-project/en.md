---
id: m3-sensor-project
lang: en
title: "Project: a sensing device that makes decisions"
minutes: 150
outcomes:
  - "Build a multi-sensor decision-making device."
  - "Make its decisions sound and responsive."
  - "Document and test thoroughly."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build a device that understands its situation

Build a sensing device in simulation that reads multiple sensors and makes sound decisions based on them — like an environmental monitor that reacts to conditions, or a smart device that responds to its situation — responsive, well-tested, and documented.

## Concept

This integrates the week into a **decision-making sensing device**: it reads **multiple sensors** (W3), combines them into **sound decisions** (W3.2), and acts (outputs from W2), staying **responsive** (good read scheduling). Pick something genuinely useful: an **environmental monitor** (temperature + humidity + light → warnings and responses), a **smart device** reacting to its situation, or similar. The decisions should be **sound** (correct logic, handling sensor imperfections and edge cases so it doesn't react to noise or make bad calls) and the device **well-tested** across conditions in the simulator. You document what it senses, how it decides, and how it responds. The result is a device that genuinely perceives its situation and acts on it — the heart of useful embedded and IoT devices, and the sensing foundation your connected devices will build on.

## Watch it done

Alusine builds an environmental monitor: it reads temperature, humidity and light, smooths them, and makes sound calls — warn if too hot, adjust if too dark — handling noisy readings and edge cases, tested across conditions. 'It perceives its situation from several senses and decides well,' he says. 'Sound decisions, responsive, tested. That is a real sensing device — and the foundation of any IoT product that reacts to the world.'

## Lab

1. Build a device reading multiple sensors and making sound decisions (e.g. an environmental monitor).
2. Ensure decisions are sound (correct logic, handle imperfections/edge cases, not reacting to noise).
3. Keep it responsive; test thoroughly across conditions.
4. Commit the device and documentation (what it senses, decides, does).

## Your variation

Add a decision that requires combining sensors (so no single reading triggers it) and explain why that's more robust.

## Workplace note

A multi-sensor device that makes sound, responsive decisions is the heart of useful embedded and IoT systems — a device that perceives its situation and acts well. Building one, well-tested and robust to sensor imperfections, is a strong demonstration of embedded sensing skill.
