---
id: m1-what-is-embedded
lang: en
title: "What embedded systems are and their constraints"
minutes: 120
outcomes:
  - "Explain what an embedded system is."
  - "Contrast a microcontroller with a computer."
  - "Reason about embedded constraints."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Understand the computers inside everything

Embedded systems are the tiny computers inside almost everything — appliances, vehicles, sensors, medical devices. Learn what makes a system embedded, how a microcontroller differs from a regular computer, and the constraints (limited memory, power, no OS) that make embedded programming its own discipline.

## Concept

An **embedded system** is a computer built into a device to do a specific job — not a general-purpose PC. At its heart is usually a **microcontroller**: a whole tiny computer on one chip (processor, memory, and input/output pins) that's cheap, low-power, and runs one program directly. It differs sharply from a regular computer: **tiny memory** (kilobytes, not gigabytes), **no operating system** (often your code runs directly on the metal), **direct hardware control** (you read and set physical pins), and **hard constraints** (power, cost, size, real-time timing). These constraints make embedded its own discipline: you think about every byte and every microsecond, and your program interacts directly with the physical world. Understanding what embedded is, and its constraints, frames everything you'll build.

## Watch it done

Alusine holds up the idea: 'There's a computer in your fridge, your phone charger, the delivery van's engine — doing one job, on a chip costing cents, with kilobytes of memory and no operating system.' He contrasts it with a PC: 'No gigabytes, no OS to lean on, direct control of physical pins, and timing that must be exact. That's why embedded is its own craft — you count every byte.'

## Lab

1. Explain what an embedded system is, with real examples.
2. Contrast a microcontroller with a regular computer (memory, OS, hardware control).
3. Explain the key embedded constraints (memory, power, timing, cost/size) and why they shape the discipline.
4. Commit the explainer.

## Your variation

Pick one everyday device and describe what its embedded system does and what constraints it works under.

## Workplace note

Understanding what embedded systems are and the constraints they work under frames the whole discipline. Embedded programming means thinking about memory, power, timing and direct hardware control — a mindset quite different from regular software.
