---
id: m2-power
lang: en
title: "Power management and efficiency"
minutes: 120
outcomes:
  - "Reason about power consumption."
  - "Use sleep modes."
  - "Design for battery/efficiency."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Make a device last on a battery

Many embedded devices run on batteries or must be efficient, so power matters enormously. Learn what consumes power, how to use sleep modes to cut consumption dramatically, and how to design a device that lasts — the difference between a battery device running for days versus hours.

## Concept

Power is a first-class concern in embedded, especially for **battery-powered** or remote devices. The microcontroller and peripherals consume power constantly when active; the key technique is **sleep modes** — putting the device into a low-power state when it has nothing to do, waking only when needed (on a timer or an interrupt — W6.1). A device that sleeps between brief bursts of work can consume a tiny fraction of the power of one running flat out, turning hours of battery life into weeks or months. Designing for power means: do work in bursts and sleep in between, turn off peripherals when unused, read sensors only as often as needed, and wake on events rather than polling constantly. Understanding power — what consumes it and how sleep modes slash it — is essential for real-world devices that can't be plugged in, which is a huge share of IoT.

## Watch it done

Alusine shows a device running constantly, draining a battery in hours. Then he designs it to sleep: wake every few seconds (or on an event), take a reading, send it, sleep again — consuming a fraction of the power, lasting weeks instead of hours. 'Most IoT devices run on batteries in places you cannot easily reach,' he says. 'Sleep between bursts of work and the same device lasts months. Power design is what makes remote devices viable.'

## Lab

1. Explain what consumes power in an embedded device.
2. Use/describe sleep modes to cut consumption (wake on timer or event, sleep otherwise).
3. Design a device's behaviour for efficiency (burst-and-sleep, peripherals off when unused).
4. Commit a power-efficient design and a note on the savings approach.

## Your variation

Estimate (qualitatively) how much longer a battery lasts if a device sleeps most of the time versus running constantly, and why.

## Workplace note

Power management — using sleep modes and efficient design — is essential for the huge class of battery-powered and remote embedded/IoT devices. It's the difference between a device that lasts hours and one that lasts months, and it makes remote deployments viable.
