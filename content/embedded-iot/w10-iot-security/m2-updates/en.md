---
id: m2-updates
lang: en
title: "Secure updates and device lifecycle"
minutes: 120
outcomes:
  - "Explain secure firmware updates."
  - "Reason about the device lifecycle."
  - "Design for updatable, manageable devices."
kit: "lil-embedded-iot@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Alusine Bah
**Subject:** Keep devices secure over their whole life

A device deployed for years will need updates — to fix bugs and security holes — but updating remote devices securely is hard, and devices that can't be updated stay vulnerable forever. Learn about secure firmware updates (OTA) and designing for a manageable device lifecycle.

## Concept

Devices live for **years**, and over that time bugs and **security vulnerabilities** are found — so they need **updates**. But updating deployed devices is hard: they're remote (often unreachable physically), numerous, and an update mechanism is itself a security risk (if an attacker can push a malicious 'update', they own the device). **Over-the-air (OTA) updates** let you update remotely, but must be **secure**: the device must verify an update is genuine (signed by you) before installing it, so a malicious update is rejected. The deeper point is the **device lifecycle**: designing devices to be **updatable, manageable and eventually retireable** from the start — because a device that can't be securely updated is one that stays vulnerable forever once a flaw is found (a huge real IoT problem). You learn how secure OTA updates work and reason about designing for a manageable lifecycle, so your devices can be kept secure over their whole deployed life.

## Watch it done

Alusine explains the trap: 'A flaw is found in a device deployed for five years — if you cannot update it securely, it stays vulnerable for five years.' He describes secure OTA: the device only installs an update it can verify is genuinely signed by you, so a malicious update is rejected. 'Design for updates and lifecycle from the start — or you ship devices that can never be fixed. That is how the IoT security disaster happens.'

## Lab

1. Explain why deployed devices need updates and why updating them securely is hard.
2. Explain secure OTA updates (verifying an update is genuine/signed before installing).
3. Reason about the device lifecycle (updatable, manageable, retireable by design).
4. Commit the write-up (with an update-handling design if feasible in simulation).

## Your variation

Explain why an insecure update mechanism is worse than no update mechanism, and how signing fixes it.

## Workplace note

Secure updates (OTA) and lifecycle design are what keep IoT devices secure over their years-long deployed life. A device that can't be securely updated stays vulnerable forever once a flaw is found — a root cause of the IoT security crisis — so designing for updatability is essential.
