---
id: m2-build-lab
lang: en
title: "Build your own isolated practice lab"
minutes: 150
outcomes:
  - "Build an isolated testing lab."
  - "Keep it safely contained."
  - "Add intentionally-vulnerable targets."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Build a safe place to practise

You only ever practise on targets you control. Build your own isolated practice lab — an attacker machine and intentionally-vulnerable target machines on a private, contained network — so you can learn safely and legally, with no risk to any real system.

## Concept

A **lab** is where offensive security is learned safely and legally: an **isolated network** (a private virtual network, not connected to the internet or any real network) containing an **attacker machine** (e.g. Kali Linux, which bundles the standard tools) and **intentionally-vulnerable targets** (purpose-built learning systems like Metasploitable, deliberately-vulnerable VMs, or vulnerable web apps — made for exactly this). The key property is **isolation/containment**: your testing can never reach or affect anything outside the lab, so there's no risk and no legality question. You build this with virtualization (VirtualBox/VMware) or containers, on a private host-only network. This lab is your only target for the whole course — everything you practise, you practise here, on systems you own and that are built to be tested.

## Watch it done

Mustapha builds the lab: an isolated host-only network, a Kali attacker VM, and intentionally-vulnerable target VMs — all contained so nothing can reach the outside. 'This is your dojo,' he says. 'Everything you do, you do here, on targets built to be broken. Isolated, so there's zero risk and zero legal question. Never, ever practise outside it.'

## Lab

1. Build an isolated practice lab: a private, contained virtual network.
2. Add an attacker machine (e.g. Kali) and intentionally-vulnerable target(s).
3. Verify the lab is isolated (cannot reach any real/external network).
4. Commit documentation of your lab setup and its isolation.

## Your variation

Explain exactly how you verified the lab is isolated, and why isolation is the property that makes practice safe and legal.

## Workplace note

Building an isolated lab is what makes learning offensive security safe and legal. It's the contained environment where you can practise real techniques on real (vulnerable) targets with zero risk to anyone — the only place this practice should ever happen.
