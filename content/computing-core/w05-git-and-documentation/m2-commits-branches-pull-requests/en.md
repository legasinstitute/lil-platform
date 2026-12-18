---
id: m2-commits-branches-pull-requests
lang: en
title: "Branches, merges and pull requests"
minutes: 150
outcomes:
  - "Create branches, switch between them and merge."
  - "Resolve a merge conflict."
  - "Push to GitHub and use a pull request for review."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Two people, one script

Fatmata is adding the Makeni depot to the report script while you add a "top IP" section. Last time two people edited the same file, one person's work disappeared. Use branches and pull requests: each change reviewed before it reaches `main`.

## Concept

A **branch** is a movable pointer to a line of commits. `main` holds the reviewed, working version. You make changes on a **feature branch**, then **merge** them back.

```bash
git switch -c add-top-ip        # create and switch to a new branch
# edit, add, commit
git switch main
git merge add-top-ip            # bring the branch's commits into main
git branch -d add-top-ip
git log --oneline --graph --all
```

**Merge conflicts** happen when two branches change the same lines. Git stops and marks the file:

```
<<<<<<< HEAD
for comp in api sync labels auth db; do
=======
for comp in api sync labels auth db makeni; do
>>>>>>> add-makeni
```

You edit the file to the correct result, delete the markers, then `git add` and `git commit`. Talk to the other person if unsure.

**Remotes and GitHub**

```bash
git remote add origin https://github.com/YOU/kfl-tools.git
git push -u origin main
git push -u origin add-top-ip
git pull                         # fetch and merge others' changes
```

A **pull request (PR)** on GitHub (or a merge request on GitLab) proposes merging a branch: reviewers read the diff, comment, request changes, and automated checks run. Only then is it merged. Many teams protect `main` so changes can arrive only through reviewed PRs, exactly as LIL's own repository does.

**Authentication:** GitHub does not accept account passwords for Git; use the GitHub CLI login, a credential manager, or an SSH key. Never paste tokens into scripts or chats.

**Visual:** the step-through "Branches as a timeline" draws main and two feature branches as coloured lines, a conflict at one commit, and the merge.

## Watch it done

Kwame and Fatmata each branch from `main`. Fatmata's PR merges first. When Kwame merges `main` into his branch, a conflict appears in the loop line. He combines both changes (keeps `makeni` and his new section), commits, pushes, and Fatmata reviews his PR and approves it.

## Lab

1. Create a free GitHub account if you do not have one, and push `kfl-tools` to a **private** repository.
2. Create branch `add-top-ip`, add the top-IP section to `report.sh`, push, and open a pull request with a clear description.
3. Create branch `add-makeni` from `main` that edits the same loop line; merge it into `main` first (via a PR), then update `add-top-ip` from `main` and resolve the conflict.
4. Ask a classmate (LIL community) to review your PR, or review it yourself in the GitHub interface leaving at least two comments; then merge.
5. Run `lil-check cc-w05-m2` in your repository (it checks branch history, a resolved conflict, and two merged PR branches in the log).

## Your variation

A teammate force-pushed to `main` and three people's commits disappeared. How would branch protection and pull requests have prevented this?

## Check

Answer the questions in this Mission's check.

## Workplace note

Code review through pull requests is standard in professional teams: it catches bugs, spreads knowledge and creates an audit trail. Writing a clear PR description (what, why, how tested) is a skill employers notice immediately.
