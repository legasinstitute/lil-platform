---
id: m2-analog-pwm
lang: en
title: "Analog input and PWM output"
minutes: 150
outcomes:
  - "Read analog inputs (ADC)."
  - "Produce analog-like output with PWM."
  - "Work with real-world varying signals."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Work with the analog world

The physical world isn't just on/off — it varies. Learn to read **analog** inputs (a varying voltage, like a light or temperature sensor) with an ADC, and to produce analog-like output with **PWM** (dimming an LED, controlling motor speed) — so your devices can sense and control continuously, not just switch.

## Concept

Many real signals are **analog** (continuously varying), not digital. To read them, a microcontroller uses an **ADC (analog-to-digital converter)**: it reads a varying input voltage (from a sensor — a potentiometer, light sensor, temperature sensor) and gives you a number in a range. To *output* an analog-like signal, microcontrollers use **PWM (pulse-width modulation)**: switching a pin on and off very fast, varying the proportion of on-time (duty cycle), which averages out to an effective analog level — used to dim LEDs, control motor speed, and more. Understanding ADC (read varying inputs) and PWM (produce varying outputs) lets your devices interact with the continuous physical world — sensing how much, and controlling how much, not just whether. You read an analog sensor and control an output with PWM in the simulator.

## Watch it done

Alusine reads a simulated light sensor via the ADC — a number that rises and falls with the light — and uses PWM to dim an LED smoothly in response. 'The world varies,' he says. 'ADC lets you read how much — how bright, how hot, how far the dial is turned. PWM lets you control how much — dim this, slow that. Now your device works in the analog world, not just on/off.'

## Lab

1. Read an analog input (ADC) from a simulated sensor (e.g. a potentiometer or light sensor).
2. Produce analog-like output with PWM (e.g. dim an LED or set a value).
3. Combine them: an output that varies with an analog input.
4. Commit the program and a note on ADC and PWM.

## Your variation

Explain what PWM duty cycle is and how switching a pin fast produces an effective analog level.

## Workplace note

Reading analog inputs (ADC) and producing analog-like output (PWM) lets embedded devices work with the continuous physical world — sensing and controlling 'how much', not just on/off. These are essential skills for any device that interacts with real sensors and actuators.
