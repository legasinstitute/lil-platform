---
id: m1-the-document-hierarchy
lang: en
title: "The document hierarchy"
minutes: 150
outcomes:
  - "Tell policies, standards, procedures and guidelines apart."
  - "Write each at the right level."
  - "Keep documents short and maintainable."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Our policies read like manuals

Our documents mix high-level rules with step-by-step instructions, so nobody updates them. Classify the eight extracts in `documents.csv`.

## Concept

- **Policy**: high-level, mandatory statement of intent approved by management. Short, rarely changes. "All access must be approved by the information owner."
- **Standard**: mandatory, specific, measurable requirements supporting a policy. "Passwords at least 12 characters; MFA on email and VPN."
- **Procedure**: step-by-step instructions for a task. Changes when tools change.
- **Guideline**: recommended practice; advice, not mandatory. "Consider using a password manager."

Keeping these separate means the board approves short policies once, while specialists update standards and procedures as technology changes. Every document has an owner, version, approval date and review date.

**Interactive:** The document hierarchy. One rule about access, written at four levels. Each one has another author and another life.

## Watch it done

Ngozi classifies D6, laptops encrypted with AES-256 and keys in device management: specific and mandatory: a standard. D8, "consider locking your screen": a guideline.

## Lab

1. Run `lil-check seed grc-g5`. Read `GRC/G5/documents.csv`.
2. Write `GRC/G5/document-types.csv` (`id,type`) with `policy`, `standard`, `procedure`, `guideline`.
3. Run `lil-check grc-g5-m1`.

## Your variation

Rewrite D3 (a procedure) as a one-sentence policy statement and a two-line standard.

## Check

Answer the questions in this Mission's check.

## Workplace note

Clean document hierarchies make audits faster and policies actually followed.
