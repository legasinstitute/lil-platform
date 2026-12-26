---
id: m2-team-workflow
lang: en
title: "Team workflows: branching models and pull requests"
minutes: 120
outcomes:
  - "Apply a branching strategy."
  - "Run a good pull-request process."
  - "Protect main with reviews and checks."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Set up how a team ships safely

Teams need agreed rules, not chaos. Set up a branching workflow (trunk-based or GitHub-flow) for a KFL repo: feature branches, pull requests with review, protected main, and required status checks before merge.

## Concept

A branching model is a team agreement about how code reaches production safely. **GitHub-flow / trunk-based**: short-lived feature branches, pull requests reviewed by a peer, and **branch protection** on main (no direct pushes; require review and passing CI before merge). This gives you the two things ops needs: main is always deployable, and every change is reviewed and tested. You'll configure these protections for real — the same controls this very project uses (work on a branch, open a PR, never push to main).

## Watch it done

Mohamed sets up a repo: main is protected, direct pushes blocked, PRs require one review and green CI. He opens a feature branch, a PR, gets it reviewed, and only then can it merge. He tries to push to main directly and is correctly refused. 'The rules make main trustworthy,' he says.

## Lab

1. Choose and document a branching model for a KFL repo.
2. Configure branch protection on main (no direct push; require review and status checks).
3. Demonstrate the full flow: feature branch -> PR -> review -> checks -> merge.
4. Write a short CONTRIBUTING guide for the team; commit it.

## Your variation

Add a PR template that prompts for what changed, how it was tested, and any risk — small friction that raises quality a lot.

## Workplace note

A clear branching workflow with protected main and reviewed PRs is how teams ship fast without breaking production. Without it, main becomes a minefield nobody trusts.
