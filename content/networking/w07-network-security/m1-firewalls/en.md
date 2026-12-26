---
id: m1-firewalls
lang: en
title: "Firewalls and NAT with nftables"
minutes: 150
outcomes:
  - "Write firewall rules."
  - "Understand stateful filtering and NAT."
  - "Apply default-deny."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Control what traffic is allowed

A network without a firewall is open to everything. Learn to control traffic with nftables (Linux's firewall): write rules that allow only what's needed, understand stateful filtering and NAT, and apply a default-deny posture — on your virtual network.

## Concept

A **firewall** filters traffic by rules (source, destination, port, protocol). The right posture is **default-deny**: block everything, then allow only what's explicitly needed — the opposite of allowing everything and blocking known-bad. **Stateful** filtering tracks connections so replies to allowed outbound traffic are permitted automatically (you don't hand-allow every return packet). **NAT** (network address translation) lets many private hosts share one public address and hides the internal network. On Linux, **nftables** does all this. Writing correct, minimal, default-deny rules is a core security skill — and a classic source of self-inflicted outages if done carelessly.

## Watch it done

Aminata writes an nftables policy: default-deny, allow established/related (stateful), allow outbound web and DNS, allow SSH only from the admin subnet. She tests — permitted traffic flows, everything else is blocked. She adds NAT so internal hosts reach the internet via one address. 'Default-deny and least access,' she says. 'Allow what you need, nothing more.'

## Lab

1. Write an nftables policy with a default-deny posture.
2. Allow only needed traffic (stateful established/related, specific services).
3. Add NAT so internal hosts can reach outside via one address.
4. Test that permitted traffic flows and everything else is blocked; commit the ruleset.

## Your variation

Add a rule that logs dropped packets, and show the log catching a blocked connection attempt — visibility into what the firewall stops.

## Workplace note

Writing correct, minimal, default-deny firewall rules is a fundamental security skill for any network or systems role. Done well it's the backbone of network security; done carelessly it's a common cause of outages and breaches alike.
