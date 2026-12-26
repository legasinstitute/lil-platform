---
id: m3-services-project
lang: en
title: "Project: core network services for KFL"
minutes: 150
outcomes:
  - "Deliver reliable addressing and naming."
  - "Make the services robust."
  - "Document operations."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Make KFL's network self-service

Deliver KFL's core network services: DHCP and DNS across your network so every host gets correct addressing and internal names work reliably — with sensible configuration, redundancy awareness, and documentation so the team can operate them.

## Concept

This makes your network self-sufficient: hosts across the (virtual) network get correct addressing automatically, internal naming works, and external names still resolve (forwarding). You configure it sensibly (right pools per subnet, reservations for servers, internal zone for KFL names), think about **reliability** (what happens if the DNS/DHCP server dies — and why redundancy matters for these critical services), and document operations (how to add a host, a record, a reservation; how to troubleshoot). These are the services whose failure takes a whole network down, so operating them well is high-stakes, high-value work.

## Watch it done

Aminata delivers KFL's services: per-subnet DHCP, internal DNS zone, external forwarding, server reservations, all documented with runbook-style ops notes and a clear statement of the redundancy risk. 'When DNS or DHCP goes down, the whole network feels down,' she says. 'So we run them carefully and we plan for failure.'

## Lab

1. Deliver DHCP and DNS across your KFL virtual network (per-subnet pools, internal zone, external forwarding, reservations).
2. Note the reliability risk and why these services need redundancy.
3. Document operations (add a host/record/reservation; troubleshoot).
4. Commit the configs, the ops docs and verification.

## Your variation

Add a troubleshooting checklist for 'a host can't get online' that walks DHCP then DNS — the two usual suspects, in order.

## Workplace note

Delivering reliable core network services — and understanding why they need redundancy — is high-value operations work. When these fail everything fails, so operating them well is exactly the kind of responsibility that defines a network engineer.
