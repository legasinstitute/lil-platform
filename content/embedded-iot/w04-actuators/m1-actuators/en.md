---
id: m1-actuators
lang: en
title: "Actuators: making the device act on the world"
minutes: 150
outcomes:
  - "Control common actuators."
  - "Drive motors and servos."
  - "Reason about power and driving.."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Let your device move and act

Sensors let a device perceive; actuators let it act — motors, servos, relays, displays. Learn to control common actuators (including motors and servos), and understand the practical realities of driving them (they often need more power than a pin can give, hence drivers) in the simulator.

## Concept

**Actuators** turn a device's decisions into physical action: **motors** (spin — for wheels, fans, pumps), **servos** (move to a precise angle — for steering, arms, valves), **relays** (switch high-power devices on/off), displays, buzzers. You control them from code: a servo by sending it a position (often via PWM — W2), a motor's speed by PWM, a relay by a digital output. A crucial practical reality: most actuators need **more power than a microcontroller pin can supply**, so you drive them through a **driver** (a transistor, motor driver, or relay module) — the pin controls the driver, the driver powers the actuator. (In the simulator this is modelled; the principle is essential for real hardware.) Understanding actuators — how to control each type and how to drive them with adequate power — is what lets a device act on the world, the output side of everything embedded.

## Watch it done

Alusine controls a servo (sending it precise angles) and a motor (varying speed with PWM). He explains the power reality: 'A pin can blink an LED, but it cannot power a motor — you would burn out the pin. You drive the motor through a driver: the pin says how much, the driver supplies the power.' In the simulator it just works, but he stresses: 'On real hardware, respecting power is what keeps your device from frying.'

## Lab

1. Control common actuators in the simulator (e.g. a servo to precise angles, a motor's speed with PWM).
2. Explain how each type is controlled from code.
3. Explain why actuators usually need a driver (power) and the pin-controls-driver pattern.
4. Commit the program and a note on controlling and driving actuators.

## Your variation

Explain what would happen if you tried to power a motor directly from a microcontroller pin, and why a driver is needed.

## Workplace note

Controlling actuators — and understanding how to drive them with adequate power — is what lets an embedded device act on the physical world. It's the output half of embedded (sensors in, actuators out), essential for any device that does something physical.
