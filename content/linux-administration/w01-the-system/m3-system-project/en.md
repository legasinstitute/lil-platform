---
id: m3-system-project
lang: en
title: "Project: document and baseline a Linux system"
minutes: 150
outcomes:
  - "Produce a full system profile."
  - "Baseline its state."
  - "Document for operations."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Know a system inside out

Produce a complete profile of a Linux system (a VM or container you control): what it is, what it runs, who uses it, its resources and configuration — a baseline document an admin could use to operate it and spot changes.

## Concept

A system baseline is the document you wish you had when something breaks. It records the system's identity (distro, version, kernel), its **resources** (CPU, memory, disk layout), its **users and access**, the **services it runs**, key **configuration**, and its **normal state** (load, free space). With a baseline you can spot what changed when something goes wrong, hand the system over to a colleague, and operate it confidently. Producing one forces you to actually understand a system end to end — the first thing a good admin does with a machine they're responsible for.

## Watch it done

Sorie profiles a server: distro and kernel, disk layout, the four services it runs, its users, and its normal load and free space. He writes it as a baseline doc. 'Now I know this machine,' he says. 'When something changes, I'll see it. When a colleague takes over, they'll understand it. That's where administration starts.'

## Lab

1. Profile a Linux system you control: identity (distro/version/kernel), resources, users, services, key config.
2. Record its normal state (load, free space, running services) as a baseline.
3. Write it as a document an admin could operate the system from.
4. Commit the baseline profile.

## Your variation

Add a 'what to check first if this system is slow or full' section built from the baseline — turning the profile into a troubleshooting aid.

## Workplace note

Producing a complete system baseline is the foundational admin skill: it forces real understanding of a machine and gives you the reference that makes operating, troubleshooting and handing it over possible.
