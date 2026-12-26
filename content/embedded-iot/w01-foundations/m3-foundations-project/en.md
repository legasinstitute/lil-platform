---
id: m3-foundations-project
lang: en
title: "Project: a first embedded device in simulation"
minutes: 150
outcomes:
  - "Build a small embedded program."
  - "Combine inputs and outputs."
  - "Document the device."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build your first little device

Build a small but complete embedded device in simulation: it reads an input (a button) and controls outputs (LEDs) in response, running continuously — a first real device that reacts to the physical world, built entirely in the simulator.

## Concept

This is your first complete little **device**: combining **input** (reading a button — a digital input pin) and **output** (controlling LEDs) in a continuous loop, so the device **reacts to the physical world** (press the button, something happens). You handle the realities of digital input (a button press is a pin going high/low; you may need to handle it cleanly) and structure the program as the classic embedded loop (read inputs, decide, set outputs, repeat). The result is a small device with actual behaviour — the foundation of everything from a thermostat to a game controller. Building it in the simulator means you can design, run and debug a real embedded device with no hardware. You document what it does and how.

## Watch it done

Alusine builds a little device: press the button and the LEDs cycle through a pattern; it runs forever, reading the button each loop and updating the LEDs. 'Input, decide, output, repeat — that's the shape of every embedded device,' he says. 'This little thing reacts to the physical world. From here it's the same idea, scaled up: a thermostat, a controller, an IoT sensor. And it all runs in the simulator.'

## Lab

1. Build a small embedded device in simulation that reads an input (button) and controls outputs (LEDs).
2. Structure it as the embedded loop (read inputs, decide, set outputs, repeat), running continuously.
3. Handle the input cleanly.
4. Commit the program and documentation of what the device does.

## Your variation

Add a simple state (e.g. the button cycles through modes) so the device remembers something between loops — your first embedded state.

## Workplace note

Building a first complete embedded device — reading input, controlling output, reacting to the world in a continuous loop — is the foundation of all embedded work. Doing it in a simulator means you can build and debug real devices with no hardware, and the pattern scales to anything.
