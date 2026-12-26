---
id: m1-hardening
lang: en
title: "Hardening a Linux server"
minutes: 150
outcomes:
  - "Apply a hardening baseline."
  - "Reduce attack surface."
  - "Justify each hardening step."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Make a server hard to attack

A default install is not a secure server. Harden a KFL server to a recognised baseline: reduce attack surface, lock down access and services, apply the key protections — and understand why each step matters, not just follow a checklist.

## Concept

Hardening systematically reduces what an attacker can do. The core steps, many of which you've met: **minimise attack surface** (remove unneeded packages and services — what isn't there can't be attacked), **secure access** (key-only SSH, no root login, least-privilege sudo — W2, W6), **firewall default-deny** (W6), **keep patched** (W4), **secure services** (least privilege, not exposed — W8), and apply OS-level protections. Recognised baselines (**CIS Benchmarks**) give a vetted checklist, but the skill is **understanding** each control's purpose so you apply it sensibly, not blindly. Hardening is cumulative: each step closes a door, and together they make a server genuinely hard to compromise.

## Watch it done

Sorie hardens the KFL server against a CIS baseline: removes services nobody uses, confirms key-only SSH and default-deny firewall, ensures patching, locks down the database, and checks OS protections — understanding and noting why each matters. 'A default install trusts too much,' he says. 'Hardening closes every door you're not using — and knowing why beats following a checklist blindly.'

## Lab

1. Harden a KFL server against a recognised baseline (e.g. CIS): minimise services/packages, secure access, firewall, patching, service security.
2. For each step, note what it protects against (understand, don't just check off).
3. Verify the hardening (e.g. fewer open ports, no password SSH, patched).
4. Commit the hardening steps with rationale and verification.

## Your variation

Run a basic audit (e.g. Lynis) before and after and show the improvement — measurable hardening.

## Workplace note

Hardening a server to a baseline, with understanding, is a core security skill directly protecting the organisation. Reducing attack surface is the most effective defence there is, and knowing why each control matters is what separates a security-minded admin from a checklist-follower.
