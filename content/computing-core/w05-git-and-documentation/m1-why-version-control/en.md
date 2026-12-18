---
id: m1-why-version-control
lang: en
title: "Why version control"
minutes: 120
outcomes:
  - "Explain what version control solves and how Git stores history."
  - "Install and configure Git; create a repository; make, inspect and undo commits."
  - "Write useful commit messages."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** report_final_v3_REAL.sh

Your morning report script now exists in four copies on three machines, and nobody knows which is current. Last week someone "fixed" it and broke the counts, and we could not go back. From now on, every script and config we write lives in Git.

## Concept

**Version control** records every change to a set of files: who, when, what and why. You can see history, compare versions, undo mistakes, work in parallel and review changes before they go live.

**Git** is the standard tool. Key ideas:

- A **repository** (repo) is a folder whose history Git tracks (in a hidden `.git` folder).
- A **commit** is a snapshot of chosen changes with a message, author and date, identified by a hash such as `3f9a2c1`.
- The **working tree** is your files now; the **staging area** holds the changes you have chosen for the next commit.

```bash
git config --global user.name "Aminata Kamara"
git config --global user.email "aminata@example.org"
git init kfl-tools && cd kfl-tools
git status
git add report.sh            # stage
git commit -m "Add morning courier log report"
git log --oneline
git diff                     # unstaged changes
git diff --staged            # staged changes
git show 3f9a2c1
git restore report.sh        # discard unstaged changes to a file
git revert 3f9a2c1           # new commit that undoes an old one (safe for shared history)
```

**Good commit messages:** a short summary in the imperative ("Fix error count for empty days"), and if needed a blank line and a body saying why. One logical change per commit.

**What not to commit:** passwords, tokens and keys (use `.gitignore` for local secret files and environment variables), large binary files, generated output. A secret pushed to a shared repository must be treated as leaked and changed, even if you delete it later, because history keeps it.

**Visual:** the step-through "Three areas" moves a file from working tree to staging area to a commit, then shows `restore` and `revert` going back.

## Watch it done

Kwame puts the report script under version control, adds a `.gitignore` with `reports/` and `.env`, commits, then demonstrates a mistake: he changes `grep -c` to `grep`, commits by accident, sees the wrong counts, runs `git log --oneline`, `git show HEAD`, and `git revert HEAD`. History shows both the mistake and the fix.

## Lab

1. Install Git (`sudo apt install git` or `winget install --id Git.Git -e`) and set your name and email.
2. Create `kfl-tools` in `CC/W05/` and commit your Week 1 sysinfo script and Week 3 `report.sh` as separate commits with good messages.
3. Add a `.gitignore` for `reports/`, `*.log` and `.env`.
4. Make a deliberate bad change, commit it, then undo it with `git revert`. Make an uncommitted change and discard it with `git restore`.
5. Run `lil-check cc-w05-m1`. It reads your repository's history (at least four commits, a revert, a .gitignore, and no secrets in any commit).

## Your variation

A colleague committed a file containing the courier API token to the shared repository, then deleted the file in the next commit. Is the problem solved? What must happen now?

## Check

Answer the questions in this Mission's check.

## Workplace note

Git is used in almost every software, cloud, network-automation and security team; infrastructure, dashboards and even policies (like LIL's own) are kept in Git. Leaked secrets in repositories are one of the most common causes of cloud breaches, which is why LIL's own CI scans every change with gitleaks.
