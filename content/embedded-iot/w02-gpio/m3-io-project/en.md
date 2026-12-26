---
id: m3-io-project
lang: en
title: "Project: an interactive embedded device"
minutes: 150
outcomes:
  - "Build a device using digital and analog I/O."
  - "Make it respond meaningfully to input."
  - "Document and test it."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build a device that senses and responds

Build an interactive embedded device in simulation that uses both digital and analog I/O meaningfully: it senses the environment (analog + digital inputs) and responds with varied output (LEDs, PWM) — a genuine little device, like a light that brightens as the room darkens or a controller with multiple inputs.

## Concept

This integrates the week into a real interactive **device** combining **digital I/O** (W2.1 — buttons, LEDs, reliable with pull resistors/debouncing) and **analog I/O** (W2.2 — ADC sensing, PWM output). It should do something **meaningful**: e.g. an automatic light that reads ambient light (ADC) and sets an LED's brightness (PWM) inversely, with a button to toggle modes (digital); or a simple instrument/controller with several inputs and varied outputs. You structure it well (the embedded loop, clean I/O handling, state for modes) and **test** it across its behaviours in the simulator. The result is a device with genuine, useful behaviour built from the I/O fundamentals — demonstrating you can combine sensing and actuation into something that actually does a job, which is the essence of embedded.

## Watch it done

Alusine builds an automatic light: it reads the ambient-light sensor (ADC) and dims the LED up as the room darkens (PWM), with a button to switch between auto and manual modes (digital, debounced, with state). He tests it across lighting and modes. 'Senses the world, responds usefully,' he says. 'Digital and analog together, doing a real job. That is a device — and it is the same skills behind a thermostat or a smart light.'

## Lab

1. Build an interactive device using both digital (buttons/LEDs) and analog (ADC/PWM) I/O meaningfully.
2. Make it do something useful (e.g. auto-brightness light, a multi-input controller) with modes/state.
3. Structure it well (embedded loop, clean I/O) and test across its behaviours.
4. Commit the device and documentation.

## Your variation

Add a sensible response to an edge case (e.g. what the device does at the extremes of the sensor range).

## Workplace note

Building an interactive device that senses and responds — combining digital and analog I/O into useful behaviour — is the essence of embedded systems. It demonstrates you can turn the I/O fundamentals into a real device that does a job, which scales to any embedded product.
