---
id: m1-digital-io
lang: en
title: "Digital I/O and MicroPython in depth"
minutes: 150
outcomes:
  - "Use digital input and output confidently."
  - "Handle input issues (debouncing, pull resistors)."
  - "Write clean MicroPython for hardware."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Master controlling pins

Build real fluency controlling a microcontroller with MicroPython: digital input and output, the issues that trip up beginners (pull resistors, button bounce), and clean code for hardware — the everyday skills all embedded work rests on.

## Concept

Digital I/O is the bread and butter of embedded. **Output**: set a pin high/low to control LEDs, relays, anything digital. **Input**: read a pin's state — but with real-world issues: a floating input reads randomly unless you use a **pull-up/pull-down resistor** (often built into the microcontroller, configured in code) to give it a definite default; and a mechanical button **bounces** (one press registers as many rapid changes) unless you **debounce** it (in code or hardware). You also learn to write **clean MicroPython for hardware**: clear pin setup, readable logic, no blocking where it matters. These everyday skills — reliable digital I/O, handling pull resistors and debouncing — are what make embedded programs actually work rather than behave erratically, and they come up constantly.

## Watch it done

Alusine shows a button reading erratically — a floating input — then fixes it with a pull-up resistor configured in code: now it reads cleanly. He shows one press registering as five (bounce), then debounces it. 'These two — pull resistors and debouncing — trip up every beginner,' he says. 'Reliable digital I/O is the foundation. Get it right and your devices behave; get it wrong and they act possessed.'

## Lab

1. Use digital output and input confidently in MicroPython.
2. Configure pull-up/pull-down resistors and explain why a floating input is a problem.
3. Debounce a button input (code or hardware) and show the before/after.
4. Commit clean, well-structured MicroPython for the hardware.

## Your variation

Explain what a floating input is and why a pull resistor is needed, with the erratic behaviour it causes.

## Workplace note

Reliable digital I/O — with pull resistors and debouncing handled — is the everyday foundation of embedded programming. These issues trip up every beginner, and handling them is what makes embedded programs behave predictably instead of erratically.
