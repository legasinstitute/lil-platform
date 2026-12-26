---
id: m1-interrupts
lang: en
title: "Interrupts and responsive timing"
minutes: 150
outcomes:
  - "Use interrupts for responsiveness."
  - "Avoid blocking the main loop."
  - "Reason about timing correctly."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Make a device respond instantly

A device that only checks things in its main loop can miss or be slow to react to events. Learn interrupts — letting the hardware call your code immediately when something happens — and how to avoid blocking the main loop, so your devices are responsive and don't miss events.

## Concept

In a simple loop, a device only notices an event (a button press, a sensor trigger) when the loop gets around to checking — so it can be slow or miss brief events, especially if something in the loop **blocks** (a long delay or slow operation). **Interrupts** solve this: you tell the hardware to **immediately** call a small handler function the moment an event occurs (a pin changes, a timer fires), regardless of where the main loop is. This makes devices **responsive** (react instantly) and able to catch brief events. The disciplines: keep interrupt handlers **short** (do the minimum, set a flag, let the main loop do the work), and **avoid blocking** the main loop (use non-blocking timing — check elapsed time rather than sleeping — so the device stays alive). Understanding interrupts and non-blocking timing is what separates responsive, reliable devices from sluggish ones that miss things.

## Watch it done

Alusine shows a device missing a quick button tap because the loop was in a long delay. He adds an interrupt: now the tap is caught instantly, the handler just sets a flag, and the main loop acts on it. He replaces the blocking delay with non-blocking elapsed-time checks. 'Interrupts catch events the instant they happen,' he says. 'Short handlers, no blocking in the loop — that is a responsive device that never misses anything.'

## Lab

1. Use an interrupt to respond immediately to an event (e.g. a pin change).
2. Keep the interrupt handler short (set a flag; let the main loop do the work).
3. Replace blocking delays with non-blocking timing so the loop stays responsive.
4. Commit the program and a note on interrupts and non-blocking timing.

## Your variation

Explain why interrupt handlers must be short and why blocking the main loop makes a device unresponsive.

## Workplace note

Interrupts and non-blocking timing are what make embedded devices responsive and reliable — reacting instantly and never missing events or stalling. They're essential skills for any device that must respond to the real world promptly.
