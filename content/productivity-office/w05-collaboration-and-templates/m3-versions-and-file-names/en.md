---
id: m3-versions-and-file-names
lang: en
title: "Versions and file names"
minutes: 120
outcomes:
  - "Find the correct current version of a document."
  - "Name files with a consistent rule."
  - "Archive old versions and record what you did."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Which one is final?

The shared drive has six copies of the ops report: "FINAL", "final (2)", "FINAL really"... Someone sent the wrong one to the board last month. Find the approved version, name it properly, archive the rest and tell me what you did.

## Concept

**File names lie; content tells the truth.** Open each file and look for the version number, status (Draft or Approved) and date. The latest file is not always the approved one.

**A naming rule** that sorts correctly and says what the file is:

`YYYY-MM-DD_topic_version.ext`, for example `2027-02-14_ops-report_v1-2.odt`

- Date first, in ISO format, so files sort by date.
- Lowercase, hyphens inside words, underscores between parts.
- No spaces, no "final", no "new", no "copy".
- Version as `v1-2` (major-minor). Increase the minor number for small edits, the major number for a new approved release.

**Folders**: keep one **current** (or "clean") folder with only the approved version, and an **archive** folder for the rest. Delete only **exact duplicates** (same content), and record it.

**Version history**: LibreOffice can keep versions inside a file (File > Versions) and cloud drives keep history, but a clear name and folder rule still matter when files are emailed.

**Interactive:** The shared drive. Six files are called 'ops report'. Mariama wants the approved one in two minutes.

## Watch it done

Mohamed opens each file. "ops report FINAL really.odt" is version 1.3 but a Draft. "ops report final (2).odt" is version 1.2, Approved by him on 14 February. "Copy of ops report.odt" is identical to "ops report FINAL.odt". He copies the approved file to `clean/2027-02-14_ops-report_v1-2.odt`, moves the four others to `archive/` with rule-based names, deletes the copy, and logs each step.

## Lab

1. Open each file in `OFFICE/W05/shared-drive/` and note its version, status and date.
2. Put the approved version, renamed by the rule, in `OFFICE/W05/clean/`.
3. Put the four other distinct versions, renamed by the rule, in `OFFICE/W05/archive/`. Delete the exact duplicate.
4. Write `OFFICE/W05/versions.csv` with columns `old_name,new_name,action` (actions: current, archived, deleted duplicate).
5. Run `lil-check of-w05-m3`.

## Your variation

Look at your own Downloads or Documents folder. Rename five files using the rule.

## Check

Answer the questions in this Mission's check.

## Workplace note

Sending the wrong version is one of the most common and embarrassing office mistakes. A simple naming rule, used by the whole team, prevents it.
