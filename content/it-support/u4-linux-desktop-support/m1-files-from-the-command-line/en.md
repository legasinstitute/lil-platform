---
id: m1-files-from-the-command-line
lang: en
title: "Files from the command line"
minutes: 180
outcomes:
  - "Move around the Linux file system with the shell."
  - "Find files by name, size and date."
  - "Measure disk use."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** The shared folder is full

Our Linux file server's share is nearly full. Before we buy disks, find out what is in it. A copy of part of it is in `ITS/M4/share/`. Use the command line, not the file manager, so you can repeat it on the server.

## Concept

Many servers, kiosks and cheap laptops run **Linux**. Support staff need the shell (Terminal; on Windows use **WSL** with Ubuntu, from the setup Mission).

**Moving around**: `pwd` (where am I), `ls -lh` (list with sizes), `cd folder`, `cd ..`, `tree` if installed. Paths are case-sensitive and use `/`.

**Finding files**: `find share -name '*.pdf'` (by name), `find share -size +1M` (bigger than 1 MB), `find share ! -newermt 2026-01-01` (not modified since 1 January 2026), `find share -type f | wc -l` (count files). `ls -lS` sorts by size, largest first.

**Disk use**: `du -sh share/*` shows each folder's total; `du -sb share/archive` gives exact bytes; `df -h` shows how full each file system is.

**Careful**: `rm` deletes without a recycle bin. Move to an archive folder first and confirm with the owner. Never run commands from the internet that you do not understand, especially with `sudo`.

**Interactive:** Answering with find and du. The share is full. Four short commands tell you what lies there, and none of them changes anything.

## Watch it done

Ama runs `find share -type f -name '*.pdf' | wc -l` to count PDFs, `ls -lSR share | head` to spot big files, and `du -sb share/archive` for the archive's exact size. She records each command so the server admin can rerun them.

## Lab

1. Run `lil-check seed its-m4`, open a terminal (WSL, macOS or Linux) and `cd` into `ITS/M4`.
2. Answer the four Files questions in `questions.md` and write `ITS/M4/files-answers.csv` (`question,answer`).
3. Write every command you used in `ITS/M4/commands.md`.
4. Run `lil-check its-m4-m1`.

## Your variation

Run `du -sh ~/* | sort -h` on your own computer (WSL, macOS or Linux). What uses the most space?

## Check

Answer the questions in this Mission's check.

## Workplace note

Command-line skills are what separate desktop support from systems support. They work over SSH on any server in the world.
