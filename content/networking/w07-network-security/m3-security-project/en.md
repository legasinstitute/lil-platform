---
id: m3-security-project
lang: en
title: "Project: secure KFL's network and test it"
minutes: 180
outcomes:
  - "Apply firewall and segmentation together."
  - "Test the security, not just assume it."
  - "Report posture and residual risk."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Secure the network and prove it

Secure your KFL virtual network for real: apply your zone design and firewall rules, then test the security like an attacker would — confirm the blocks hold and the allowed paths work — and report the network's security posture with any residual risk.

## Concept

Security you haven't tested is security you don't have. You apply the firewall rules (W7.1) that enforce your zone policy (W7.2) on the virtual network, then **test adversarially**: from each zone, try to reach what you shouldn't (should fail) and what you should (should work), probe for open ports, and confirm default-deny actually denies. You fix any gaps the testing reveals and write a **posture report**: what's protected, what's allowed and why, what residual risk remains, and what you'd monitor. This test-and-report discipline is exactly how network security is validated before a network is trusted.

## Watch it done

Aminata applies the rules and then attacks her own network from the public zone: port scans blocked, finance unreachable, the one allowed path works. She finds one over-broad rule, tightens it, re-tests, and writes the posture report with the residual risks. 'Assuming it's secure isn't security,' she says. 'Testing it is.'

## Lab

1. Apply your zone design and firewall rules to the KFL virtual network.
2. Test adversarially from each zone: confirm blocks hold and allowed paths work; probe for open ports.
3. Fix gaps the testing reveals.
4. Write a security posture report (protected, allowed-and-why, residual risk, what to monitor); commit it.

## Your variation

Add one monitoring recommendation (what traffic or events KFL should watch) based on what your testing showed matters.

## Workplace note

Applying and then adversarially testing network security — and reporting posture and residual risk honestly — is exactly what a security-minded network engineer does. Tested security is trusted security.
