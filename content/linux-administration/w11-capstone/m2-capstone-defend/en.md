---
id: m2-capstone-defend
lang: en
title: "Capstone part 2: present and defend your server"
minutes: 180
outcomes:
  - "Present a server build and operations."
  - "Defend security, reliability and design decisions."
  - "Reflect on trade-offs and improvements."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Own the server in front of the room

Present your server as you would to KFL's engineering leadership: a walkthrough of the build and operations, the key decisions (why this access model, this storage layout, this backup/recovery design, this hardening), how it's monitored and recovered, honest limits, and a roadmap — then defend your choices under questioning.

## Concept

System administration includes explaining and standing behind your work. Prepare a presentation and a short written summary: the **build and operations walkthrough** (reproducible build, the stack, automation), the **key decisions** (access model, storage, backup/recovery, hardening — and why), the **reliability and security story** (tested recovery time, security posture and residual risk), the **honest limits** (what you'd add with more time/budget: redundancy, HA), and a **roadmap**. Then field hard questions — how you'd recover from a specific failure, where the biggest risk is, why these security choices — the way an admin who owns a production server must. This judgement and communication is what makes the technical work trusted.

## Watch it done

Sorie walks through the server build and operations, explains why access is least-privilege and storage is separated, shows the tested 90-minute recovery and the security posture with residual risk, and names the single points of failure honestly with an HA roadmap. Under questions he walks through recovering from a disk failure and defends his hardening choices. Clear, confident, honest — the owner.

## Lab

1. Prepare a presentation and written summary of your server for a mixed (technical + leadership) audience.
2. Cover the build/operations walkthrough, key decisions, reliability/security story, honest limits and roadmap.
3. Prepare answers to hard questions (a specific failure recovery, biggest risk, security choices).
4. Deliver or record the presentation; commit the summary and materials.

## Your variation

Include a 'what I'd do differently / add next' reflection — honest self-critique signals engineering maturity.

## Workplace note

A Linux administrator who can build and operate a production-grade server and then present and defend it credibly — on security, reliability and design — to engineers and leaders is ready for real responsibility. This is the capstone of the capstone: the server, and the ownership of it.
