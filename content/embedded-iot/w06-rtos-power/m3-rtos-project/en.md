---
id: m3-rtos-project
lang: en
title: "Project: a responsive, efficient device"
minutes: 150
outcomes:
  - "Build a device that is responsive and efficient."
  - "Combine interrupts, non-blocking timing and power."
  - "Prove its responsiveness and efficiency."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Build a device that reacts fast and lasts long

Build a device in simulation that is both responsive and power-efficient: it reacts instantly to events (interrupts, non-blocking timing) yet sleeps to save power when idle — the combination real battery-powered IoT devices need. Prove it catches events and conserves power.

## Concept

This integrates the week into a device with the two properties real IoT devices need together: **responsiveness** (W6.1 — interrupts and non-blocking timing so it reacts instantly to events and never stalls) and **efficiency** (W6.2 — sleeping when idle to conserve power). These can tension (a sleeping device must still wake instantly for events — solved by waking on interrupts), and balancing them is the real skill: the device sleeps most of the time but **wakes immediately** on an event or timer, does its brief work responsively, and sleeps again. You build such a device (e.g. a sensor node that sleeps, wakes on a trigger or schedule, reacts and reports, sleeps again) and **demonstrate** both properties — it catches events promptly and spends most of its time asleep. This responsive-yet-efficient design is exactly what a real battery-powered IoT device requires, and building it demonstrates mature embedded design.

## Watch it done

Alusine builds a sensor node that sleeps most of the time but wakes instantly on an interrupt (an event) or a timer, does its work responsively, and sleeps again. He shows it catching a quick event despite being mostly asleep, and spending the vast majority of its time in low power. 'Responsive AND efficient — reacts fast, lasts long,' he says. 'That balance, via waking on interrupts, is exactly what a real battery IoT device needs.'

## Lab

1. Build a device that is responsive (interrupts, non-blocking timing) and power-efficient (sleeps when idle).
2. Make it wake immediately on events/timer, do brief work, and sleep again.
3. Demonstrate both: it catches events promptly and spends most time asleep.
4. Commit the device and documentation of its responsiveness and efficiency.

## Your variation

Explain how waking on interrupts resolves the apparent tension between sleeping (efficiency) and reacting instantly (responsiveness).

## Workplace note

A device that is both responsive and power-efficient — reacting instantly yet sleeping when idle — is exactly what real battery-powered IoT devices require. Building one that balances these via wake-on-interrupt demonstrates the mature embedded design that makes remote connected devices work.
