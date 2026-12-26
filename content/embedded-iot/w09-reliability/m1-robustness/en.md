---
id: m1-robustness
lang: en
title: "Robust firmware: devices that don't crash"
minutes: 150
outcomes:
  - "Write robust, defensive firmware."
  - "Handle errors and bad input."
  - "Recover from faults."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build firmware that keeps running

An embedded device often can't be rebooted by hand — it must keep running on its own, for months, in the field. Learn to write robust firmware: defensive code that handles errors and bad input, and recovers from faults, so the device doesn't crash and stay dead.

## Concept

Embedded devices run **unattended** — in a wall, a vehicle, a remote location — so a crash that needs a human to reboot is often a failure that lasts until someone physically visits. Robust firmware is **defensive**: it handles **errors** (a sensor read fails, a network call times out — catch it and respond sensibly, don't crash), validates **input/data** (bad or out-of-range readings handled, not acted on blindly), and **recovers from faults** (if something goes wrong, get back to a working state rather than hang). The mindset is that **anything that can fail, will** — sensors glitch, networks drop, data corrupts — and the firmware must keep functioning or recover, not die. You write robust firmware for a device: defensive error handling, data validation, and fault recovery, so it keeps running reliably. This reliability mindset is essential for devices that must run on their own.

## Watch it done

Alusine hardens a device's firmware: every sensor read and network call wrapped so a failure is handled, not fatal; readings validated so a glitch does not cause a bad action; and a recovery path so a fault returns to a working state. 'This device might be in a van for a year with no one to reboot it,' he says. 'Anything that can fail will — so the firmware handles it and keeps going. A device that crashes and stays dead has failed its one job: to keep running.'

## Lab

1. Write robust firmware: defensively handle errors (failed sensor reads, network timeouts).
2. Validate data/input (handle bad/out-of-range readings; don't act on them blindly).
3. Recover from faults (return to a working state rather than hang/crash).
4. Commit the robust firmware with a note on the reliability measures.

## Your variation

Give an example of something that can fail on a device and show how your firmware keeps running despite it.

## Workplace note

Robust firmware — defensive, error-handling, fault-recovering — is essential for embedded devices that run unattended. A device that keeps running (or recovers) despite failures does its job; one that crashes and stays dead in the field has failed, so reliability is paramount.
