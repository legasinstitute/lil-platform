---
id: m3-git-automation
lang: en
title: "Project: automate quality with Git hooks and conventions"
minutes: 120
outcomes:
  - "Add pre-commit checks."
  - "Enforce commit conventions."
  - "Make quality automatic, not manual."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Make good practice automatic

Good practice that relies on memory fails. Add automation to a KFL repo: pre-commit hooks that lint and check before code is committed, and a commit-message convention — so quality is enforced by the tooling, not by nagging.

## Concept

The cheapest place to catch a problem is before it's committed. **Pre-commit hooks** run linters, formatters and quick checks locally before a commit is accepted (use the `pre-commit` framework so the config is shared and versioned). A **commit convention** (e.g. Conventional Commits) makes history readable and can drive changelogs and versioning. The principle: encode standards in tooling so they happen automatically and consistently, rather than depending on each person remembering — exactly how a disciplined project (like this one) stays clean.

## Watch it done

Mohamed adds a shared pre-commit config that runs a linter and a secret-scanner, and sets a commit-message check. He tries to commit a file with a lint error and a hard-coded key — both are blocked before the commit lands. 'The tooling enforces the standard so humans don't have to,' he says.

## Lab

1. Add a shared pre-commit config to a repo (linter, formatter, a secret-scan hook).
2. Adopt and enforce a commit-message convention.
3. Demonstrate that bad commits (lint error, hard-coded secret) are blocked locally.
4. Document the setup so the team can adopt it; commit it.

## Your variation

Add a hook or check that blocks large files and obvious secrets — preventing two of the most common, costly repo mistakes.

## Workplace note

Encoding standards in hooks and conventions makes quality automatic and consistent across a team. It's the same philosophy as CI, applied at the earliest, cheapest point — the developer's own machine.
