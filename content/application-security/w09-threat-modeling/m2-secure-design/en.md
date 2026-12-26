---
id: m2-secure-design
lang: en
title: "Secure design principles"
minutes: 150
outcomes:
  - "Apply secure design principles."
  - "Design in defence in depth."
  - "Choose secure defaults."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Design security in from the start

Security isn't only about fixing bugs; it's about designing systems that are secure by nature. Learn the enduring secure-design principles — least privilege, defence in depth, fail securely, secure defaults, minimise attack surface — and apply them to improve a KFL design.

## Concept

Secure design principles are timeless rules that prevent vulnerabilities by construction: **least privilege** (every component/user has only what it needs), **defence in depth** (multiple layers, so one failure isn't fatal — you've seen this all course), **fail securely** (an error denies access, doesn't grant it), **secure defaults** (the safe choice is the default; security isn't opt-in), **minimise attack surface** (less exposed = less to attack), **complete mediation** (check every access), and **don't trust input or clients**. 'Insecure design' is its own OWASP category because bolting security onto a flawed design doesn't work. You apply these principles to improve a KFL design — making it secure by structure, not by patches.

## Watch it done

Hawa reviews a KFL design and improves it by principle: tightens each component to least privilege, adds a second layer so one failure isn't catastrophic (defence in depth), makes the error path deny by default (fail securely), and flips an insecure default to secure. 'You can't patch your way out of an insecure design,' she says. 'These principles build security into the structure.'

## Lab

1. Take a KFL design and review it against secure-design principles.
2. Improve it: apply least privilege, defence in depth, fail securely, secure defaults, minimised attack surface.
3. Explain how each change prevents vulnerabilities by construction.
4. Commit the improved design and rationale.

## Your variation

Find one place in the design where the current behaviour 'fails open' (grants access on error) and redesign it to fail securely.

## Workplace note

Secure design principles prevent vulnerabilities by construction rather than patching them after. Applying them is what distinguishes software that's secure by nature from software held together by fixes — a senior, highly-valued capability.
