---
id: m1-ci-basics
lang: en
title: "Continuous integration: test every change automatically"
minutes: 120
outcomes:
  - "Build a CI pipeline."
  - "Run tests and linters on every push."
  - "Make the pipeline fast and clear."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Test every change, automatically

CI means every change is built and tested automatically, so bugs are caught in minutes not production. Build a GitHub Actions pipeline for a KFL repo that runs linters and tests on every push and pull request, and blocks merge if they fail.

## Concept

**Continuous integration** runs an automated pipeline on every change: check out code, install deps, lint, run tests. If anything fails, the PR can't merge (tie it to the branch protection from W2). A good pipeline is **fast** (cache dependencies, run jobs in parallel) and **clear** (a red/green signal and readable logs). CI is the safety net that makes frequent, confident changes possible — the whole team's work is verified the same way, every time. This project's own `stack` and validation checks are exactly this.

## Watch it done

Mohamed writes a GitHub Actions workflow: on every push and PR it installs deps (cached), lints, and runs the test suite. He pushes a breaking change and the pipeline goes red and blocks merge; he fixes it and it goes green. 'Now no one can merge broken code,' he says.

## Lab

1. Write a GitHub Actions workflow that runs on push and pull request.
2. Have it install dependencies (cached), lint, and run the test suite.
3. Tie it to branch protection so failing checks block merge.
4. Prove it: push a breaking change (red), then a fix (green). Commit the workflow.

## Your variation

Add a status badge to the README and make the pipeline run jobs in parallel to speed it up; note the time saved.

## Workplace note

A CI pipeline that tests every change and blocks bad merges is the foundation of modern software delivery. It's what lets a team move fast without constantly breaking things.
