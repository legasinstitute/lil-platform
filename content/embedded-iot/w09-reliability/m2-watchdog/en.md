---
id: m2-watchdog
lang: en
title: "Watchdogs and failsafes"
minutes: 120
outcomes:
  - "Use a watchdog timer."
  - "Design failsafe behaviour."
  - "Ensure a device always recovers."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Guarantee a stuck device recovers

Even robust firmware can get stuck — so embedded devices use a watchdog to force a recovery, and failsafe design so a fault doesn't cause harm. Learn to use a watchdog timer and design failsafe behaviour, so a device always recovers and fails safely.

## Concept

No matter how careful the code, a device can still **hang** (an infinite loop, a deadlock, a hardware glitch). A **watchdog timer** is the last-resort recovery: a hardware timer that **resets the device** unless your code regularly 'pets' it — so if the code hangs and stops petting it, the watchdog times out and **reboots** the device automatically, recovering from a hang with no human. You use it carefully (pet it in normal operation, let it fire if genuinely stuck). Alongside, **failsafe design** ensures that if a device fails, it fails **safely** — the outputs go to a safe state (a valve closes, a heater turns off), not a dangerous one. Together, a watchdog (always recovers from a hang) and failsafe behaviour (a fault causes no harm) make a device dependable even against unforeseen failures. You add a watchdog and failsafe behaviour to a device, so it always recovers and fails safely — the last line of embedded reliability.

## Watch it done

Alusine adds a watchdog: in normal operation the code pets it regularly, but he simulates a hang — the code stops petting it, and the watchdog reboots the device automatically, recovering with no human. He adds failsafe outputs: on fault, the actuator goes to its safe state. 'The watchdog guarantees recovery from a hang,' he says. 'Failsafe design guarantees a fault does no harm. Together, the device is dependable even when something you did not foresee goes wrong.'

## Lab

1. Add a watchdog timer to a device (pet it in normal operation; let it reset on a hang).
2. Demonstrate it recovering the device from a simulated hang.
3. Design failsafe behaviour (outputs go to a safe state on fault).
4. Commit the device and a note on watchdogs and failsafes.

## Your variation

Explain the difference between a watchdog (recovers from a hang) and failsafe design (fails safely), and why you need both.

## Workplace note

A watchdog (guaranteeing recovery from a hang) and failsafe design (guaranteeing a fault causes no harm) are the last line of embedded reliability — making a device dependable even against unforeseen failures. They're essential for any device that must run unattended and safely.
