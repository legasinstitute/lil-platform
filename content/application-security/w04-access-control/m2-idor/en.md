---
id: m2-idor
lang: en
title: "IDOR and object-level authorization"
minutes: 150
outcomes:
  - "Recognise IDOR vulnerabilities."
  - "Enforce object-level authorization."
  - "Fix resource access bugs."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop users reaching others' data

A very common, damaging bug: changing an ID in a URL and seeing someone else's data. Learn insecure direct object references (IDOR) and object-level authorization, and fix an app so users can only reach resources that are actually theirs.

## Concept

**IDOR** (insecure direct object reference) happens when an app exposes a resource by an identifier (e.g. /invoice/123) and fails to check that the requesting user is **authorized for that specific object** — so changing 123 to 124 shows another user's invoice. It's a specific, rampant form of broken access control. The fix is **object-level authorization**: on every request for a resource, verify server-side that the current user owns or may access *that exact object* — not just that they're logged in, and not relying on the ID being hard to guess (that's not security). You fix IDOR in an app, applying object-level checks consistently.

## Watch it done

Hawa changes an ID in a URL and sees another user's data — classic IDOR. She fixes it: every resource fetch now verifies the object belongs to the current user, server-side. 'Unguessable IDs aren't a defence — attackers just try them,' she says. 'Check ownership of the specific object, every time. That's object-level authorization, and it stops a very common breach.'

## Lab

1. Identify IDOR in an app (a resource reachable by changing an ID, without an ownership check).
2. Fix it with object-level authorization (verify the current user may access that exact object, server-side).
3. Apply the check consistently across resource accesses.
4. Verify and commit, explaining why unguessable IDs aren't a defence.

## Your variation

Explain why relying on hard-to-guess IDs (UUIDs) is not access control, even though it's better than sequential IDs.

## Workplace note

Fixing IDOR with consistent object-level authorization prevents one of the most common and damaging real-world breaches — users accessing each other's data. It's a concrete, high-value secure-coding skill.
