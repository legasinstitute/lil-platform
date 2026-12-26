---
id: m1-vpn-concepts
lang: en
title: "VPNs and tunnels: secure connections over untrusted networks"
minutes: 120
outcomes:
  - "Explain what a VPN does."
  - "Describe tunnelling and encryption."
  - "Reason about VPN use cases."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand secure tunnels

Remote work and site-to-site links need secure connections over the untrusted internet. Learn what a VPN actually does — tunnelling and encryption — and the main use cases, so you understand the tool before you build one.

## Concept

A **VPN** creates a secure, encrypted **tunnel** across an untrusted network (the internet), so traffic inside it is confidential and the two ends behave as if on the same private network. **Tunnelling** wraps your packets inside encrypted packets; **encryption** keeps them confidential and tamper-evident; authentication ensures you're talking to the right peer. Main use cases: **remote access** (a worker securely reaching the office network) and **site-to-site** (linking two offices over the internet). A VPN is not anonymity or a cure-all — it's a tool for confidentiality and private connectivity over hostile networks, and understanding exactly what it protects (and doesn't) matters.

## Watch it done

Aminata explains a remote worker's VPN: their traffic to KFL is wrapped in an encrypted tunnel to the VPN server, so even over public Wi-Fi no one can read it, and they can reach internal services as if in the office. 'A VPN gives you a private, encrypted link over a public network,' she says. 'It's not invisibility — it's confidentiality and private reach.'

## Lab

1. Explain what a VPN does: tunnelling, encryption, authentication.
2. Describe remote-access and site-to-site use cases.
3. State clearly what a VPN does and doesn't protect.
4. Commit the explainer.

## Your variation

Add a short comparison of split-tunnel vs full-tunnel and when each makes sense.

## Workplace note

Understanding VPNs — what they protect, how, and their real use cases — is essential for secure remote access and multi-site networking, both ubiquitous in modern organisations. It also corrects common misconceptions about what a VPN is for.
