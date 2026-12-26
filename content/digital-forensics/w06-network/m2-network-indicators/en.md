---
id: m2-network-indicators
lang: en
title: "Indicators and reconstructing network-based activity"
minutes: 150
outcomes:
  - "Identify indicators of compromise in traffic."
  - "Reconstruct an attack's network activity."
  - "Corroborate network with other evidence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Trace the attack across the network

Reconstruct the network side of an incident: identify indicators of compromise in the traffic, trace the sequence of network activity (initial contact, command-and-control, exfiltration), and corroborate it with the other evidence sources — building the network narrative of an attack.

## Concept

An attack usually has a **network footprint**: initial contact, **command-and-control** (the attacker communicating with compromised systems — often periodic 'beaconing'), lateral movement, and **exfiltration**. You identify **indicators of compromise (IOCs)** in the traffic (suspicious addresses, beaconing patterns, known-bad signatures, unusual protocols) and **reconstruct the sequence** of network activity across the capture. Crucially you **corroborate** with disk, memory and logs — the network shows communication, the other sources show what happened on the hosts, and together they form the full picture. This network narrative is a key part of understanding an attack: how it got in, how it was controlled, and what left.

## Watch it done

Fatmata traces the attack's network side: the initial connection, then regular beaconing to a command-and-control address, then a burst of exfiltration. She lists the IOCs and corroborates the timing with the memory and log findings. 'The network shows how it was controlled and what left,' she says. 'Join it with the host evidence and you have the whole attack.'

## Lab

1. Identify indicators of compromise in a practice capture (bad addresses, beaconing, unusual protocols).
2. Reconstruct the sequence of network activity (initial contact, C2, exfiltration).
3. Corroborate the network narrative with other evidence (disk/memory/logs) where available.
4. Commit the network reconstruction and IOC list.

## Your variation

Explain what 'beaconing' looks like in a capture and why its regularity is a giveaway of command-and-control.

## Workplace note

Reconstructing an attack's network activity and identifying IOCs — corroborated with host evidence — is central to understanding how an attack worked. It reveals the attacker's control and exfiltration, which host evidence alone can't fully show.
