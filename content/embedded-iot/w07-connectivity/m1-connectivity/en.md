---
id: m1-connectivity
lang: en
title: "Connecting a device to the network"
minutes: 150
outcomes:
  - "Connect a device to WiFi."
  - "Make network requests from a device."
  - "Reason about IoT connectivity."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Put your device on the network

The 'Internet' in IoT means connecting devices to networks. Learn to connect a simulated microcontroller to WiFi and make network requests — so your device can send data out and receive commands, turning a standalone device into a connected one.

## Concept

**IoT** = embedded devices **connected** to networks, so they can send data to and receive commands from the wider world. Many microcontrollers (like the ESP32) have **WiFi** built in. You connect the device to a network (credentials — handled as secrets, not hardcoded, W10), then make **network requests** (e.g. an HTTP request to send a sensor reading to a server, or fetch a command). This transforms a standalone device into a **connected** one — a weather station that uploads readings, a controller that can be triggered remotely. You also reason about IoT connectivity realities: networks are **unreliable** (connections drop — the device must handle reconnection), and constrained devices need **efficient** communication. You connect a simulated device to the network and send/receive data, taking the first step into IoT.

## Watch it done

Alusine connects the simulated device to WiFi and has it send a sensor reading to a server over HTTP — the device is now on the network, its data flowing out. He handles a dropped connection by reconnecting. 'This is the Internet in Internet of Things,' he says. 'Your device can now send its readings anywhere and receive commands. Handle the drops — networks are unreliable — and a standalone device becomes a connected one.'

## Lab

1. Connect a simulated microcontroller to WiFi (credentials handled as secrets, not hardcoded).
2. Make a network request (e.g. send a sensor reading via HTTP; or fetch data).
3. Handle connectivity realities (reconnect on drop).
4. Commit the program and a note on IoT connectivity.

## Your variation

Explain why a device must handle dropped connections and reconnection, rather than assuming the network is always up.

## Workplace note

Connecting a device to the network — WiFi, network requests, handling unreliability — is the step that turns embedded into IoT. It's the foundation of every connected device, letting it send data out and receive commands, which is the whole point of the Internet of Things.
