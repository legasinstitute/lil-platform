---
id: m1-telemetry
lang: en
title: "Sending telemetry and storing IoT data"
minutes: 150
outcomes:
  - "Send device telemetry to a backend."
  - "Store and structure IoT data."
  - "Reason about IoT data at scale."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Get device data somewhere useful

An IoT device's data is only valuable if it reaches somewhere it can be used. Learn to send device telemetry to a backend, store it in a useful structure (time-series), and reason about the realities of IoT data — volume, timing, and making it queryable.

## Concept

IoT devices produce **telemetry** — streams of readings over time. For it to be valuable, it must reach a **backend** (via MQTT to a broker, then to a server/database, or directly) and be **stored** usefully. IoT data is naturally **time-series** (a value, with a timestamp, from a device), so it's stored and structured for that: each reading tagged with its device and time, so you can later query 'this device's temperature over the last day'. You reason about IoT data **realities**: **volume** (many devices reporting frequently add up fast — you may aggregate or sample), **timing** (readings arrive asynchronously, possibly out of order or delayed), and making it **queryable** (structured so you can analyse and visualise it). You build the path from device to stored, structured telemetry (device → broker → store) in the simulator/with a simple backend, so the data a device produces becomes data you can actually use.

## Watch it done

Alusine routes the device's readings to a backend: published over MQTT, received by a small server, stored as time-series — each reading with its device ID and timestamp, queryable later. 'The data is only worth anything if it lands somewhere useful,' he says. 'Time-series storage, tagged by device and time, so you can ask what this van reported over the last hour. And mind the volume — many devices add up fast.'

## Lab

1. Send device telemetry to a backend (device -> broker -> server/store).
2. Store it as structured time-series (reading + device + timestamp), queryable.
3. Reason about IoT data realities (volume, timing/ordering, aggregation).
4. Commit the telemetry path and a note on structuring IoT data.

## Your variation

Explain why IoT data is time-series and how that shapes how you store and query it.

## Workplace note

Getting device telemetry to a backend and storing it as structured, queryable time-series is what turns raw device data into something useful. It's the data foundation of any IoT system, and reasoning about volume and timing is essential for IoT at any scale.
