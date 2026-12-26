---
id: m1-git-deep
lang: en
title: "Git beyond the basics: branches, history, recovery"
minutes: 120
outcomes:
  - "Use branches and merges confidently."
  - "Read and rewrite history safely."
  - "Recover from mistakes."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Master the tool every team uses

DevOps lives in Git. Go beyond add/commit/push: branch and merge, read history, resolve conflicts, and recover from mistakes (reset, revert, reflog) without fear. Demonstrate each on a real repo.

## Concept

Git is the backbone of collaboration and deployment. The skills that matter in ops: **branches** (isolate work), **merges and conflict resolution** (combine it), **reading history** (log, blame, diff — what changed and why), and crucially **recovery** (revert a bad commit safely, reset when needed, and reflog to undo almost anything). Fear of Git causes bad habits (force-pushing over colleagues, giant commits). Confidence comes from knowing you can always get back to a good state.

## Watch it done

Mohamed branches, makes conflicting changes, and resolves the conflict deliberately. He reverts a bad commit on a shared branch (not reset — that rewrites shared history), and recovers a 'lost' commit with reflog. 'Once you know reflog exists,' he says, 'Git stops being scary.'

## Lab

1. On a practice repo, demonstrate branching, merging and resolving a real conflict.
2. Use log/blame/diff to investigate history.
3. Practise recovery: revert a bad commit, and recover a 'lost' one with reflog.
4. Write up when to revert vs reset and why; commit the notes.

## Your variation

Document one Git mistake you've made (or a common one) and the exact recovery steps — turning fear into a procedure.

## Workplace note

An engineer who is confident with branches, history and recovery collaborates cleanly and never destroys shared work. Git fear leads to the force-pushes and lost commits that wreck team repos.
