---
id: m2-modern-concepts
lang: en
title: "Modern networking: load balancing, SDN and zero trust"
minutes: 120
outcomes:
  - "Explain load balancing."
  - "Describe SDN and overlay networks."
  - "Explain zero-trust networking."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand where networking is going

Networking keeps evolving. Learn the modern concepts shaping it — load balancing, software-defined networking and overlays, and the zero-trust model — so you understand current architectures and can speak the language of modern network and platform teams.

## Concept

A few ideas define modern networking. **Load balancing** spreads traffic across many servers for scale and resilience (and is how one address serves millions of users). **Software-defined networking (SDN)** and **overlay networks** separate network control from hardware, letting networks be programmed and virtualised (this is how cloud and container networking scale). **Zero trust** replaces 'trust everything inside the perimeter' with 'never trust, always verify' — every request authenticated and authorised regardless of where it comes from, because the perimeter model fails once an attacker is inside (and once there's no clear perimeter at all). Understanding these lets you engage with how networks are actually built now.

## Watch it done

Aminata sketches the modern stack: a load balancer fronting many servers; an SDN/overlay abstracting the physical network so containers anywhere can talk; and zero trust meaning even an internal request must prove who it is. 'The perimeter is dissolving,' she says. 'Modern networking assumes the attacker might already be inside — so it verifies everything.'

## Lab

1. Explain load balancing (what it does, why it matters for scale and resilience).
2. Describe SDN and overlay networks and why they enable cloud/container scale.
3. Explain the zero-trust model and why it's replacing the perimeter model.
4. Commit the explainer.

## Your variation

Relate zero trust back to your least-privilege segmentation (W7) — they're the same instinct at different scales.

## Workplace note

Understanding modern networking concepts — load balancing, SDN, zero trust — lets you work with current architectures and keeps your skills relevant as networking continues to shift toward software-defined and zero-trust models.
