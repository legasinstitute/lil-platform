---
id: m1-sensors
lang: en
title: "Reading sensors: the device's senses"
minutes: 150
outcomes:
  - "Interface common sensors."
  - "Read and interpret sensor data."
  - "Handle sensor imperfections."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Give your device senses

Sensors are how an embedded device perceives the world — temperature, light, motion, distance, humidity. Learn to interface common sensors, read and correctly interpret their data, and handle their real-world imperfections (noise, calibration, units) in the simulator.

## Concept

**Sensors** convert physical quantities into signals a microcontroller can read — giving a device its senses. Some are **analog** (read via ADC — W2), many are **digital** or use a protocol (W5), and sensor libraries often handle the details. The real skills are **interfacing** (wiring and reading a sensor, often with a library), **interpreting** (converting the raw reading into a meaningful value with correct **units** — a raw ADC number becomes degrees Celsius via the sensor's formula), and handling **imperfections**: sensor data is **noisy** (jittery readings you may need to smooth/average), may need **calibration**, and has limits (range, accuracy). A device that reads sensors correctly — right units, smoothed, calibrated — perceives the world accurately; one that reads raw noisy values makes bad decisions. You interface and correctly read sensors in the simulator.

## Watch it done

Alusine reads a temperature sensor: the raw value is jittery, so he averages several readings to smooth it, and converts it to proper degrees using the sensor's formula. 'A sensor is a sense — but senses are imperfect,' he says. 'Noisy, needing the right conversion to real units, sometimes calibration. Read it correctly — smoothed, right units — and your device perceives accurately. Read it raw and it acts on nonsense.'

## Lab

1. Interface a common sensor in the simulator (e.g. temperature, light, distance).
2. Read it and interpret the data correctly (convert to meaningful values with units).
3. Handle imperfections (smooth noisy readings; note calibration/range).
4. Commit the program and a note on reading the sensor correctly.

## Your variation

Show the difference between raw noisy readings and smoothed readings, and why smoothing matters for decisions.

## Workplace note

Reading sensors correctly — right units, smoothed, aware of imperfections — is what lets an embedded device perceive the world accurately. It's a core skill for any device that senses, and the difference between a device that acts on reality and one that acts on noise.
