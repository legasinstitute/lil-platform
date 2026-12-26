---
id: m2-segmentation-security
lang: en
title: "Segmentation and least-privilege network design"
minutes: 150
outcomes:
  - "Design security zones."
  - "Enforce inter-zone policy."
  - "Apply least privilege to traffic."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Design a network that contains breaches

Design KFL's network for security, not just connectivity: security zones (e.g. public, internal, sensitive), a clear policy for what may cross between them, and least-privilege enforcement — so a breach in one zone can't freely reach the rest.

## Concept

Secure network design assumes compromise and limits blast radius. You define **zones** by trust/sensitivity (e.g. DMZ/public-facing, internal, sensitive/finance), and an explicit **inter-zone policy**: what traffic may cross which boundary, default-deny between zones, allowing only the specific flows the business needs (least privilege applied to the network). Sensitive zones are reachable only through controlled paths; public-facing services sit where a compromise is contained. This is **defense in depth** at the network layer — the firewall rules (last mission) enforce the policy you design here. It's one of the highest-impact security practices there is.

## Watch it done

Aminata designs KFL's zones: a public zone for internet-facing services, an internal zone for staff, a sensitive zone for finance reachable only from specific internal hosts on specific ports. She writes the inter-zone policy as default-deny with named exceptions. 'If the public zone is breached,' she says, 'the attacker still can't reach finance. That containment is the whole point.'

## Lab

1. Define KFL's security zones by trust/sensitivity.
2. Write an explicit inter-zone policy (default-deny between zones, least-privilege allows).
3. Map the policy to enforceable firewall rules (conceptually or on your virtual net).
4. Document the design and the threat rationale; commit it.

## Your variation

Add a 'blast radius' note: for each zone, what a compromise there could and couldn't reach under your design.

## Workplace note

Designing segmented, least-privilege network zones is one of the most effective security measures an organisation can take — it's what contains breaches. The ability to design and justify it is a high-value, in-demand skill.
