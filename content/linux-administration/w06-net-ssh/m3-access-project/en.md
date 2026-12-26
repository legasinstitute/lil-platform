---
id: m3-access-project
lang: en
title: "Project: secure remote access and a host firewall"
minutes: 150
outcomes:
  - "Combine SSH hardening and a firewall."
  - "Expose only what's needed."
  - "Document and test the access posture."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Lock down a server's access

Lock down a KFL server's access: hardened key-only SSH, a host firewall that exposes only the services that must be reachable, and a documented, tested access posture — so the server is administrable but not exposed.

## Concept

This integrates SSH hardening (W6.2) with a **host firewall** to produce a secure access posture. The firewall applies **default-deny** inbound (from your networking course): allow only the ports that must be reachable (e.g. the service's port, SSH from admin locations) and nothing else — so even if a service is accidentally listening, it isn't exposed. You combine this with key-only SSH, document the posture (what's open, to whom, why), and **test** it (the allowed access works; everything else is refused). Minimising exposure plus securing the one necessary door (SSH) is the core of server access security.

## Watch it done

Sorie sets a host firewall to default-deny, opens only the app port and SSH (from the admin network), keeps SSH key-only, documents it, and tests: the app is reachable, SSH works from admin, everything else is refused — including a service he left listening by mistake, now safely blocked. 'Expose the minimum, secure the necessary,' he says.

## Lab

1. Apply a host firewall with default-deny inbound, opening only required ports.
2. Combine with hardened key-only SSH (from admin locations where possible).
3. Document the access posture (what's open, to whom, why).
4. Test that allowed access works and everything else is refused; commit it.

## Your variation

Deliberately leave a service listening and show the firewall blocks it anyway — defense in depth against accidental exposure.

## Workplace note

Minimising a server's exposure with a default-deny host firewall, plus a hardened SSH, is the foundation of server security. It directly reduces attack surface — the most effective thing you can do to keep a server safe.
