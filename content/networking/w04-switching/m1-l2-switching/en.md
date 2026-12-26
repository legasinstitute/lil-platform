---
id: m1-l2-switching
lang: en
title: "Layer 2: MAC, switching and broadcast domains"
minutes: 120
outcomes:
  - "Explain MAC addresses and switching."
  - "Describe broadcast domains and ARP."
  - "Contrast switching and routing."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand the local network layer

Below IP is the local-network layer that actually moves frames between machines on the same network. Learn how switches use MAC addresses, what a broadcast domain is, and how ARP ties IP to MAC — the foundations of any LAN.

## Concept

On a local network, devices are identified by **MAC addresses** (burned-in hardware addresses), and a **switch** forwards Ethernet frames by learning which MAC is on which port (its MAC table). All devices a switch connects form one **broadcast domain** — a broadcast reaches them all. **ARP** bridges the layers: to send an IP packet to a local host, a device uses ARP to find that IP's MAC. Understanding L2 — switching, broadcast domains, ARP — explains how a LAN actually works and why it's different from routing between networks (next unit).

## Watch it done

Aminata shows a switch learning MACs as frames arrive, then forwarding only to the right port instead of flooding. She shows an ARP request ('who has 192.168.1.5?') and the reply, and explains the broadcast domain — everyone hears the ARP broadcast. 'Switches move frames by MAC within a network,' she says. 'Routers move packets by IP between networks. Different jobs.'

## Lab

1. Explain MAC addresses and how a switch learns and forwards by them.
2. Explain broadcast domains and how ARP resolves IP to MAC.
3. Contrast L2 switching with L3 routing (frames/MAC/local vs packets/IP/between networks).
4. Commit the explainer with an ARP example (captured or described).

## Your variation

Capture an ARP exchange in Wireshark (from W3) and point out the request and reply — theory made concrete.

## Workplace note

Understanding Layer 2 — switching, broadcast domains, ARP — is essential for LAN design, troubleshooting and security (ARP is also where several attacks live). It's the half of networking that happens before routing.
