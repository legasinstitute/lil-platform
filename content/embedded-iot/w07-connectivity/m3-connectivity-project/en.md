---
id: m3-connectivity-project
lang: en
title: "Project: a connected IoT device"
minutes: 180
outcomes:
  - "Build a connected IoT device."
  - "Send data and receive commands reliably."
  - "Handle real IoT conditions."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build a device that lives on the Internet of Things

Build a connected IoT device in simulation: it senses, publishes its data over MQTT, receives and acts on commands, and handles the realities of IoT (connection drops, efficient communication) — a real IoT device that's part of a larger system, not a standalone gadget.

## Concept

This integrates the week into a real **connected IoT device**: it **senses** (W3), **publishes** its readings over **MQTT** (W7.2) to a broker, **subscribes** to receive **commands** and acts on them (e.g. a remote instruction changes its behaviour or triggers an actuator — W4), and handles **IoT realities** — reconnecting on drops, communicating efficiently (and ideally sleeping between reports, W6). The result is a device that's a **participant in a larger system**: its data flows to wherever it's needed, and it can be controlled remotely — the essence of IoT (a fleet of such devices is a smart system). You build and test it in the simulator, handling the conditions real IoT faces. This is a genuine IoT device, demonstrating you can build connected devices that reliably send data and respond to commands as part of a system — which is what IoT engineering is.

## Watch it done

Alusine builds a connected sensor node: it reads its sensors, publishes readings over MQTT, subscribes for commands and acts on them (a remote command triggers its actuator), reconnects when the network drops, and reports efficiently. 'This is a real IoT device,' he says. 'Part of a system — its data flows out, it takes commands in, and it survives flaky networks. A fleet of these is a smart system. That is the Internet of Things.'

## Lab

1. Build a connected IoT device: senses, publishes data over MQTT, subscribes to and acts on commands.
2. Handle IoT realities (reconnect on drop; communicate efficiently; sleep between reports if applicable).
3. Make it a reliable participant in a larger system.
4. Commit the device and documentation.

## Your variation

Demonstrate a remote command changing the device's behaviour, and the device recovering from a simulated connection drop.

## Workplace note

A connected IoT device that reliably senses, reports over MQTT, responds to commands and handles network realities is a genuine participant in an IoT system — the essence of IoT engineering. Building one demonstrates you can create the connected devices that smart systems are made of.
