---
id: m1-admin-scripting
lang: en
title: "Scripting for administration"
minutes: 120
outcomes:
  - "Write robust admin scripts."
  - "Handle errors and logging."
  - "Automate a real task safely."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Automate your admin work

If you do an admin task twice, automate it. Write a robust shell script that automates a real administration task — with error handling, logging and safety — so the task is reliable and repeatable instead of manual and error-prone.

## Concept

Admin automation starts with solid scripts (building on W1 fluency): `set -euo pipefail` for fail-fast, argument validation, **logging** (so you know what ran and what happened, unattended), **error handling** (check that each step succeeded; fail safely), and **idempotency** where possible. The tasks are real admin work: a user-provisioning script, a health check, a cleanup, a report. A good admin script is one you (or a colleague) can trust to run unattended and that fails loudly rather than silently doing damage. This is the bridge from doing tasks by hand to operating systems at scale.

## Watch it done

Sorie automates user provisioning: a script that validates input, creates the account and group membership, sets up the home directory, logs every action, and fails safely if anything's wrong. 'Doing this by hand ten times means ten chances to slip,' he says. 'A good script does it the same, correct, logged way every time.'

## Lab

1. Pick a real admin task (user provisioning, health check, cleanup, report).
2. Write a robust script for it: fail-fast, argument validation, logging, error handling.
3. Make it safe to run unattended (and idempotent where possible).
4. Test success and failure paths; commit the script.

## Your variation

Add a dry-run mode and clear log output so an admin can see exactly what the script did or would do.

## Workplace note

Robust admin scripting is the foundation of operating systems efficiently and reliably. It removes toil and human error — and a script that fails loudly and logs its work is one a team can actually trust.
