---
id: m3-protocol-project
lang: en
title: "Project: a device using multiple components"
minutes: 180
outcomes:
  - "Build a device integrating several components."
  - "Use protocols and libraries together."
  - "Make it a coherent, working device."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build a device from many parts

Build a device in simulation that integrates several components over protocols — sensors, a display, actuators — into one coherent, working device, like a weather station that reads sensors and shows readings on a display, or a monitor with inputs, processing and output. A device built from real parts.

## Concept

This integrates the week into a **multi-component device**: sensors (some over I2C/SPI), a **display** for output, perhaps actuators — all integrated over their protocols and libraries into one coherent device. A classic example is a **weather station**: read temperature/humidity/pressure sensors over I2C and show the readings on a display; or a monitor/dashboard device with several inputs, processing, and clear output. The challenge is **integration**: multiple devices on the buses (addressing, timing, resources), using each correctly via its library/datasheet, and structuring the program so it all works together cleanly in the embedded loop. The result is a device built from **real components** doing a real job — which is what almost every embedded product is: a microcontroller orchestrating several peripherals. You build and test it in the simulator.

## Watch it done

Alusine builds a weather station: temperature and humidity sensors over I2C, readings shown live on a display, all orchestrated in one clean loop. 'This is what real embedded products are,' he says. 'A microcontroller orchestrating several components over their protocols. Sensors in, processing, display out — integrated and coherent. Build this and you can build almost any device, from parts.'

## Lab

1. Build a device integrating several components over protocols (e.g. sensors + a display + maybe an actuator).
2. Use each component correctly via its library/datasheet; manage the buses (addressing/timing).
3. Structure it as one coherent working device (clean embedded loop).
4. Commit the device and documentation.

## Your variation

Add clear output on the display (well-laid-out readings/status) so the device is genuinely usable on its own.

## Workplace note

Building a device from several components integrated over protocols — a microcontroller orchestrating sensors, displays and actuators — is what almost every real embedded product is. Doing it coherently demonstrates you can build genuine devices from real parts, the core of embedded engineering.
