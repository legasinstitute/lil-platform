---
id: m2-protocol-devices
lang: en
title: "Interfacing richer peripherals"
minutes: 150
outcomes:
  - "Interface a display or complex peripheral."
  - "Use device libraries correctly."
  - "Read datasheets enough to use a device."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Drive displays and complex devices

Richer peripherals — displays, advanced sensors, modules — need more than reading a pin. Learn to interface them using their libraries and, crucially, to read a datasheet enough to use a device correctly — so you can add almost any component to your projects.

## Concept

Beyond simple sensors, you'll interface richer peripherals: **displays** (show text/graphics — hugely useful for a device's own output), advanced **sensors** and **modules**. These come with **libraries** that handle the protocol and commands — you learn to use a library correctly (initialise the device, call its functions). But the key professional skill is reading a **datasheet** (the component's technical document) enough to use it: what protocol it uses, how to wire/address it, what commands/registers it has, its ranges and quirks. You rarely read a datasheet cover to cover, but being able to find the parts you need (the I2C address, the init sequence, the reading format) is what lets you use **any** component, even one with no tutorial. You interface a display or complex peripheral in the simulator, using its library and referencing its datasheet, so your devices can show information and use advanced components.

## Watch it done

Alusine adds a display to a device: he uses its library to show sensor readings on screen, and shows how he found the I2C address and init details in the datasheet when the example did not match. 'Libraries do the heavy lifting,' he says. 'But the datasheet is the truth. Learn to find what you need in it — the address, the commands, the quirks — and you can use any component, even one nobody wrote a tutorial for.'

## Lab

1. Interface a richer peripheral in the simulator (e.g. a display, or an advanced sensor/module) using its library.
2. Use the library correctly (initialise, call functions, handle the device).
3. Reference the datasheet for the detail you need (address, init, reading format).
4. Commit the program and a note on using the library and datasheet.

## Your variation

Note one piece of information you had to get from the datasheet to make the device work, and why the library alone wasn't enough.

## Workplace note

Interfacing richer peripherals — using libraries and reading datasheets enough to use any device — is what lets you add almost any component to a project. Datasheet literacy especially is a mark of a capable embedded developer, enabling you to use components beyond those with ready tutorials.
