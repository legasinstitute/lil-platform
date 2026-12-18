---
id: m3-readme-and-module-proof
lang: en
title: "Good README files and Module 1 proof"
minutes: 180
outcomes:
  - "Write a README that lets a stranger install, use and trust a tool."
  - "Document scripts with usage, examples, requirements and safety notes."
  - "Publish a documented repository of your own command-line tools as Module 1 proof."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** If you were on leave tomorrow

If you were on leave tomorrow, could Fatmata run and fix your scripts without calling you? Probably not. Write proper documentation for `kfl-tools`. It is also your Module 1 proof: the first thing you can show an employer.

## Concept

A **README** is the front door of a repository. A good one answers, in this order:

1. **What it is** in one or two sentences.
2. **Requirements**: OS, versions, packages.
3. **Install / set up**.
4. **Usage** with real examples and example output.
5. **Configuration**: settings, environment variables (names only, never values).
6. **Safety notes**: what it changes, what it never does, data it touches.
7. **Troubleshooting**: common errors and fixes.
8. **Contributing / changes**: branch and PR process.
9. **Licence** and **owner/contact**.

Write in **Markdown**: `#` headings, lists, `code` and fenced code blocks, tables. Keep sentences short. Show commands people can copy.

**Scripts document themselves too**: a header comment (purpose, usage, exit codes), and `--help` output.

**Licences**: without a licence, others may not reuse your code. MIT is short and permissive; LIL's own code uses it.

**Module 1 proof** brings Weeks 1–5 together: a public or shareable repository of your command-line tools that a tutor (and later an employer) can read, run and judge.

**Visual:** the linked view "README before and after" shows a one-line README and a complete one side by side; click each section to see the question it answers.

## Watch it done

Kwame rewrites the README for `report.sh`: one-line purpose, requirements (bash 5, grep, Ubuntu 22.04+), an example run with real output, the cron line, exit codes (0 ok, 2 bad date), safety ("read-only; never changes logs"), and a troubleshooting table. He adds `--help` to the script that prints the same usage, and an MIT `LICENSE` file.

## Lab: Module 1 proof

1. Your `kfl-tools` repository must contain at least four tools from Weeks 1–4 (for example sysinfo, baseline, report, a network check script), each runnable.
2. Write a complete `README.md` using the nine sections above. Add `--help` (or a header comment) to every script.
3. Add a `LICENSE` (MIT recommended) and a `CHANGELOG.md` with your versions.
4. All changes go through branches and at least two pull requests.
5. Add a short `docs/how-i-tested.md`: how you tested each tool, on which systems.
6. Run `lil-check cc-module1` in the repository, then submit the repository link for tutor review against the Module 1 rubric. You may make it public for your portfolio, after checking it contains no personal data or secrets.

## Your variation

Read a classmate's README (LIL community) and give three specific, kind improvement suggestions using the nine sections as your guide.

## Check

Answer the questions in this Mission's check.

## Workplace note

Teams judge colleagues by whether their work can be used without them. Runbooks, READMEs and clear handover notes are how operations teams survive staff changes and night-time incidents. A clean, documented GitHub repository is one of the strongest signals in an entry-level application.
