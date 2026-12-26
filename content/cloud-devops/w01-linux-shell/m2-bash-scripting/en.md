---
id: m2-bash-scripting
lang: en
title: "Shell scripting: automate the repetitive"
minutes: 120
outcomes:
  - "Write robust bash scripts."
  - "Handle arguments, errors and exit codes."
  - "Make scripts safe and reusable."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Automate a real ops chore

If you do it twice, script it. Write a robust bash script that automates a real ops chore for KFL (e.g. back up and rotate logs, or health-check a set of services), with argument handling, error checking and clear exit codes.

## Concept

A good ops script is reliable, not clever. The essentials: `set -euo pipefail` so it fails loudly instead of limping on, handle arguments and validate them, check exit codes, log what it does, and be idempotent where possible (safe to run twice). Scripts are the first rung of automation — before CI/CD and IaC, the humble, well-written script removes toil and human error. Write them to be read and re-run by someone else at 3am.

## Watch it done

Mohamed writes a backup script: it validates its arguments, uses `set -euo pipefail`, backs up the logs, rotates old ones, logs each step, and returns a non-zero code if anything fails so a scheduler can detect failure. He runs it twice safely. 'A script that fails silently is worse than no script,' he says.

## Lab

1. Pick a real repetitive ops chore (log backup/rotation, service health-check, cleanup).
2. Write a bash script for it with set -euo pipefail, argument validation, logging and exit codes.
3. Make it safe to run twice (idempotent where it can be); test success and failure paths.
4. Commit the script with a short usage note.

## Your variation

Add a `--dry-run` flag that shows what the script would do without doing it — a mark of a professional ops tool.

## Workplace note

Scripts that fail loudly, validate input and are safe to re-run are what let a team automate confidently. Sloppy scripts cause the outages they were meant to prevent.
