---
id: m2-control-loops
lang: en
title: "Control: responding to sensors with feedback"
minutes: 150
outcomes:
  - "Build a sense-decide-act control loop."
  - "Use feedback to control a system."
  - "Reason about simple control."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Close the loop between sensing and acting

The power of embedded is closing the loop: sense the world, decide, act, and sense the result — feedback control. Learn to build a control loop that uses sensor feedback to control an actuator toward a goal (like keeping a value at a target), the idea behind thermostats, cruise control and robotics.

## Concept

**Feedback control** closes the loop: the device **senses** a value, **compares** it to a **target**, and **acts** to reduce the difference — then senses again, continuously. A thermostat senses temperature, compares to the set point, turns heating on/off (or adjusts) to reach it, repeatedly. The simplest control is **on/off (bang-bang)** (heater on if too cold, off if too hot — with a bit of hysteresis to avoid rapid switching); more refined is **proportional** control (act more strongly the further from target). This **sense-decide-act-with-feedback** loop is the heart of countless embedded systems (temperature control, motor speed, balancing, position). You build a control loop that drives an actuator toward a target using sensor feedback in the simulator — learning to close the loop, which is where embedded gets genuinely powerful.

## Watch it done

Alusine builds a thermostat-style loop: read temperature, compare to the target, drive the actuator to close the gap, repeat — with hysteresis so it does not flicker on and off. He shows it holding the value near target despite disturbances. 'Closing the loop is where embedded gets powerful,' he says. 'Sense, compare to a goal, act, sense again. Thermostats, cruise control, robots balancing — all this same feedback idea.'

## Lab

1. Build a feedback control loop in the simulator: sense a value, compare to a target, act to reduce the difference.
2. Use on/off control with hysteresis (or simple proportional control) to avoid rapid switching.
3. Show the system holding near the target despite disturbances.
4. Commit the control program and a note on feedback control.

## Your variation

Explain why hysteresis (a dead-band) is needed in on/off control and what happens without it.

## Workplace note

Feedback control — sensing, comparing to a goal, and acting, continuously — is where embedded systems become genuinely powerful. It's the idea behind thermostats, motor control, robotics and more, and building a working control loop is a core, widely-applicable embedded skill.
