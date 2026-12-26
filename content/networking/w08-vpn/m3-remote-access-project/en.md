---
id: m3-remote-access-project
lang: en
title: "Project: secure remote access for KFL"
minutes: 150
outcomes:
  - "Design and build remote access."
  - "Integrate VPN with segmentation."
  - "Document and secure the setup."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Give KFL safe remote access

Design and build secure remote access for KFL staff: a VPN that lets remote workers reach exactly the internal resources they should — integrated with your firewall and segmentation so remote access doesn't become a backdoor — documented and tested.

## Concept

This integrates the VPN with your security design: remote workers connect via WireGuard into a controlled zone, and your firewall rules (W7) govern what they can reach — least privilege applied to remote access, so a compromised remote device can't roam the whole network. You design it (who connects, to what, how authenticated), build it, and test both that legitimate remote access works and that it respects segmentation (a remote worker can't reach finance unless policy allows). The common failure — a VPN that drops users straight into full internal access — is exactly what you avoid. You document setup and operations so KFL can run it.

## Watch it done

Aminata builds KFL remote access: staff connect via WireGuard into a remote-access zone, and firewall rules let them reach only the internal services their role needs — not everything. She tests: access works, but a remote user can't reach finance. 'A VPN that gives everyone full internal access is a backdoor,' she says. 'Remote access gets least privilege like everything else.'

## Lab

1. Design secure remote access for KFL (who connects, to what, how, with least privilege).
2. Build it with WireGuard integrated into your segmented, firewalled network.
3. Test that legitimate access works and segmentation is respected (no over-broad reach).
4. Document setup and operations; commit everything.

## Your variation

Add a note on what happens if a remote device is compromised, and how your least-privilege design limits the damage.

## Workplace note

Secure, least-privilege remote access is essential and frequently done badly (VPNs that grant everyone full access). Designing and building it to respect segmentation is high-value security work that directly protects an organisation.
