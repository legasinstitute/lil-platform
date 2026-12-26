---
id: m1-threat-model
lang: en
title: "Threat modeling with STRIDE"
minutes: 150
outcomes:
  - "Threat model a system."
  - "Apply STRIDE."
  - "Identify threats and mitigations at design time."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Find flaws before writing code

The cheapest vulnerability to fix is one you design out before writing code. Learn threat modeling — systematically identifying what could go wrong with a system and how to mitigate it — using STRIDE, and threat model a KFL feature.

## Concept

**Threat modeling** finds security flaws at **design time**, when they're cheapest to fix (far cheaper than after they ship). You model the system (what it does, its components, data flows and trust boundaries — W1), then systematically ask what could go wrong using a framework like **STRIDE**: Spoofing (identity), Tampering (data), Repudiation (denying actions), Information disclosure, Denial of service, Elevation of privilege. For each identified **threat** you decide a **mitigation** (or accept the risk). The output drives secure design and a security-testing focus. Threat modeling is one of the highest-leverage security activities because it prevents whole classes of vulnerability before a line of code is written.

## Watch it done

Hawa threat models a KFL feature: she draws its data flows and trust boundaries, then walks STRIDE — could someone spoof a user? tamper with this data in transit? escalate privilege here? For each real threat she notes a mitigation. 'We found three design-level issues in an hour,' she says. 'Fixing them now is a design change; finding them after launch is an incident. That's why we model threats early.'

## Lab

1. Model a KFL feature: its components, data flows and trust boundaries.
2. Apply STRIDE to identify threats across the categories.
3. For each real threat, decide a mitigation (or accept the risk with reasoning).
4. Commit the threat model.

## Your variation

Pick the most serious threat you found and explain how much cheaper it is to mitigate now than after launch.

## Workplace note

Threat modeling is one of the highest-leverage security activities: it prevents whole classes of vulnerability at design time, when they're cheapest to fix. Being able to threat model a system is a senior, in-demand application-security skill.
