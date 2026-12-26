---
id: m1b-first-program
lang: en
title: "Your first embedded program (in a simulator)"
minutes: 120
outcomes:
  - "Set up an embedded simulator."
  - "Write and run a first program."
  - "Control an output pin."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Make a microcontroller do something

Get hands-on immediately, with no hardware: use an online simulator to run MicroPython on a simulated microcontroller, and write the classic first embedded program — blinking an LED by controlling an output pin. The 'hello world' of embedded, done for real.

## Concept

You learn embedded by running it — and a **simulator** (Wokwi, in the browser) lets you run **MicroPython** on a simulated microcontroller (ESP32) with simulated components (LEDs, sensors), for free, with no hardware. The classic first program is **blink**: set a **GPIO pin** (a general-purpose input/output pin) as an output and toggle it on and off with delays, lighting a connected LED. Trivial as it sounds, it teaches the core embedded loop: your program controls a physical pin directly, in a forever loop, with timing. Getting blink running in the simulator means your toolchain works and you understand the fundamental act of embedded programming — controlling hardware from code. Everything builds from here.

## Watch it done

Alusine opens the simulator, wires a simulated LED to a pin, and writes a few lines of MicroPython: set the pin as output, loop forever toggling it with a delay. The LED blinks. 'Blink is the hello-world of embedded,' he says. 'Simple, but it's the whole idea — your code, controlling a physical pin, forever, with timing. And no hardware needed: the simulator runs it all.'

## Lab

1. Set up an embedded simulator (e.g. Wokwi) running MicroPython on a simulated microcontroller.
2. Write a first program that controls an output pin (blink an LED).
3. Run it and confirm the output behaves as expected.
4. Commit the program and a note on the setup.

## Your variation

Change the blink timing and add a second LED blinking at a different rate — your first taste of controlling multiple outputs.

## Workplace note

Getting a first program running in an embedded simulator — controlling a physical pin from code — is the foundational hands-on step. It proves your toolchain works and teaches the core act of embedded programming, with no hardware required.
