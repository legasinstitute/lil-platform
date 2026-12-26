---
id: m2-mqtt
lang: en
title: "MQTT: the protocol of IoT"
minutes: 150
outcomes:
  - "Explain and use MQTT."
  - "Publish and subscribe to messages."
  - "Reason about why MQTT suits IoT."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Use the messaging protocol IoT runs on

IoT devices mostly communicate via MQTT — a lightweight publish/subscribe protocol designed for constrained devices and unreliable networks. Learn how MQTT works and use it: publish sensor data and subscribe to commands, so your device joins the IoT messaging ecosystem.

## Concept

**MQTT** is the dominant IoT messaging protocol because it fits constrained devices and unreliable networks: it's **lightweight** (little overhead — good for small devices and limited bandwidth) and uses a **publish/subscribe** model. Devices **publish** messages to **topics** (e.g. a sensor publishes readings to `kfl/van12/temperature`) and **subscribe** to topics to receive messages (e.g. subscribe to `kfl/van12/command` to get commands) — all via a central **broker** that routes messages. This decouples devices (publishers don't need to know subscribers), scales to many devices, and handles the intermittent connectivity IoT faces. You use MQTT in the simulator: connect to a broker, publish sensor data, and subscribe to receive commands — joining the standard IoT messaging pattern that platforms and dashboards speak. Understanding and using MQTT is essential for building real IoT systems.

## Watch it done

Alusine connects the device to an MQTT broker: it publishes temperature readings to a topic, and subscribes to a command topic to receive instructions. 'MQTT is how IoT talks,' he says. 'Lightweight for small devices, publish/subscribe through a broker so devices do not need to know about each other, and built for flaky networks. Publish your data, subscribe for commands — now your device speaks the language of IoT.'

## Lab

1. Connect a simulated device to an MQTT broker.
2. Publish sensor data to a topic; subscribe to a topic to receive commands.
3. Explain the publish/subscribe model and why MQTT suits IoT (lightweight, decoupled, unreliable networks).
4. Commit the program and a note on MQTT.

## Your variation

Explain how publish/subscribe decouples devices, and why that's valuable when you have many devices.

## Workplace note

MQTT is the standard messaging protocol of IoT, designed for constrained devices and unreliable networks. Using it — publishing data and subscribing to commands via a broker — is essential for building real IoT systems that integrate with platforms and scale to many devices.
