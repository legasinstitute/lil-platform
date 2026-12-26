---
id: m2-reproducible
lang: en
title: "Reproducible, documented software setup"
minutes: 150
outcomes:
  - "Script a software setup."
  - "Make it reproducible."
  - "Document the system's software."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Make setups repeatable

A system set up by hand is a system nobody can rebuild. Make a software setup reproducible: script the installation and configuration so the same system can be rebuilt identically, and document exactly what's installed and why.

## Concept

Hand-configured 'snowflake' systems are a liability — undocumented, unrepeatable, impossible to recover. The fix is **reproducibility**: a script (or config-management approach) that installs and configures the needed software the same way every time, so you can rebuild the system identically, stand up a matching one, or recover from failure. You also **document** what's installed and why (a manifest), so the system is understandable. This is the admin-level version of the DevOps idea that systems should be defined, not hand-built — and it's the difference between an afternoon and a week when a server has to be rebuilt.

## Watch it done

Sorie replaces a hand-built setup with a script that installs and configures everything the server needs, idempotently, plus a manifest of what and why. He runs it on a fresh system and gets an identical one. 'Now I can rebuild this server in minutes, not days,' he says. 'Snowflakes are how a dead server becomes a week of pain.'

## Lab

1. Script the installation and configuration of a system's needed software (idempotent where possible).
2. Make it reproducible: run it on a fresh system and get an identical result.
3. Document a manifest of what's installed and why.
4. Commit the setup script and manifest.

## Your variation

Note where a config-management tool (Ansible) would be better than a script, and why, as the setup grows.

## Workplace note

Reproducible, documented software setups turn a server from an irreplaceable snowflake into something you can rebuild, replicate and recover fast. It's a core practice that dramatically reduces risk and recovery time.
