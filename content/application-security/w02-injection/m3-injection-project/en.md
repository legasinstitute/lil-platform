---
id: m3-injection-project
lang: en
title: "Project: eliminate injection in a practice app"
minutes: 150
outcomes:
  - "Find and fix all injection in an app."
  - "Apply correct, permanent defences."
  - "Verify and document the remediation."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make an app injection-proof

Systematically eliminate injection vulnerabilities from your practice app: find every injection point, fix each with the correct permanent defence (parameterisation, safe APIs), add validation as defence in depth, and verify and document the remediation — producing an app that's injection-proof by construction.

## Concept

This is a full remediation pass for one vulnerability class. You **find every injection point** (database queries, command execution, template rendering, anywhere untrusted input meets an interpreter), **fix each correctly** (parameterised queries, safe APIs — not filtering), add **input validation** as a consistent defence-in-depth layer, and **verify** each fix holds and the app still works. You **document** the remediation (what was vulnerable, how it's fixed, why the fix is permanent). The result is an app where injection is prevented by construction, not patched case by case. This systematic find-fix-verify-document pass is exactly how security remediation is done professionally.

## Watch it done

Hawa does a clean sweep: every query parameterised, every command call using safe argument-passing, consistent validation, each fix verified, all documented. 'Not whack-a-mole — systematic,' she says. 'Find the whole class, fix each correctly, verify, document. Now injection can't happen here by construction, and the next developer can see exactly why.'

## Lab

1. Find every injection point in your practice app (SQL, command, template, etc.).
2. Fix each with the correct permanent defence; add consistent input validation.
3. Verify each fix holds and the app still works.
4. Document the remediation (what was vulnerable, the fix, why it's permanent); commit it.

## Your variation

Add a short 'how to not reintroduce this' note for future developers (coding standard: always parameterise, never build shell strings).

## Workplace note

A systematic, verified, documented remediation of an entire vulnerability class is exactly how professional application security works. Eliminating injection by construction — not patching instances — is a high-value, demonstrable secure-coding skill.
