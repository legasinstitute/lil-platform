---
id: m1-protocols
lang: en
title: "I2C, SPI and UART: talking to peripherals"
minutes: 150
outcomes:
  - "Explain the common embedded protocols."
  - "Interface a device over a protocol."
  - "Choose the right protocol."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Let chips talk to each other

Most sensors, displays and peripherals communicate over standard protocols — I2C, SPI, UART. Learn how these work, how to interface a device over one of them in the simulator, and when each is used, so you can connect your microcontroller to the vast world of protocol-based components.

## Concept

Beyond simple pins, peripherals (sensors, displays, memory, other chips) communicate over **serial protocols**. The three common ones: **I2C** (two wires, many devices share the bus addressed by ID — great for connecting several sensors with few pins, moderate speed); **SPI** (faster, more wires, one device at a time selected — for displays, fast sensors); and **UART** (simple two-way serial between two devices — for modules, debugging, GPS). You usually use a **library** that handles the protocol details, but you must understand the concepts: addressing (I2C), wiring, speed trade-offs, and choosing the right one. Interfacing a device over a protocol — reading a sensor or driving a display over I2C/SPI — opens up the enormous ecosystem of protocol-based components. You interface a protocol device in the simulator and understand which protocol suits which need.

## Watch it done

Alusine connects a sensor over I2C — two wires, the device addressed by its ID on the shared bus — using a library, and reads it. He contrasts: 'I2C for several devices on two wires; SPI when you need speed, like a display; UART for simple point-to-point, like a GPS module.' He reads the device cleanly. 'Protocols open up thousands of components. Know the three and you can talk to almost anything.'

## Lab

1. Explain I2C, SPI and UART (how each works, wiring, trade-offs).
2. Interface a device over a protocol in the simulator (e.g. a sensor or display over I2C/SPI).
3. Explain when each protocol is the right choice.
4. Commit the program and a protocol comparison note.

## Your variation

Explain how I2C lets several devices share two wires, and what addressing does.

## Workplace note

Understanding and using the common embedded protocols (I2C, SPI, UART) opens up the vast ecosystem of sensors, displays and peripherals — almost all of which communicate this way. It's an essential skill for building anything beyond the simplest embedded device.
