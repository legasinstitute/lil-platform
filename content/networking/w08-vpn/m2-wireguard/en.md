---
id: m2-wireguard
lang: en
title: "Build a working WireGuard VPN"
minutes: 180
outcomes:
  - "Configure WireGuard peers."
  - "Establish an encrypted tunnel."
  - "Verify security and reach."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build a VPN that actually works

Build a real VPN with WireGuard (the modern, simple, fast standard): configure two peers with keys, bring up an encrypted tunnel between them (across your virtual network), and prove traffic flows securely and the peers can reach each other privately.

## Concept

**WireGuard** is the modern VPN: small, fast, and simple enough to configure correctly by hand — which matters, because misconfigured VPNs are a security hole. Each peer has a **key pair**; you configure each with its own private key, the peer's public key, the peer's endpoint, and the allowed IPs (what the tunnel carries). Bringing it up establishes an **encrypted tunnel**; traffic to the tunnel's addresses is encrypted and routed to the peer. You verify: the tunnel is up, traffic between the peers' tunnel addresses works, and (with a capture) the traffic on the underlying network is encrypted. Building a correct VPN by hand teaches exactly what's happening and is a genuinely useful skill.

## Watch it done

Aminata generates key pairs for two peers, writes each config (keys, endpoint, allowed IPs), and brings the tunnel up. The peers ping each other over the tunnel addresses; a capture on the underlying link shows only encrypted WireGuard packets. 'Simple enough to get right by hand,' she says, 'which is exactly why it's secure. A VPN you misconfigure is worse than none.'

## Lab

1. Generate WireGuard key pairs for two peers.
2. Configure each peer (private key, peer public key, endpoint, allowed IPs) and bring up the tunnel.
3. Prove the peers reach each other over the tunnel.
4. Capture the underlying traffic to confirm it's encrypted; commit configs and verification.

## Your variation

Add a third peer (a 'remote worker') reaching an internal host through the tunnel — a realistic remote-access setup.

## Workplace note

Being able to build a correct, working VPN with WireGuard is a directly useful, in-demand skill for secure remote access and site links. Building it by hand means you understand it well enough to configure it securely — which is the whole point.
