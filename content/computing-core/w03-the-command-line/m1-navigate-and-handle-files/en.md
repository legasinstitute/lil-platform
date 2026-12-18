---
id: m1-navigate-and-handle-files
lang: en
title: "Navigating and handling files"
minutes: 120
outcomes:
  - "Move around the file system with absolute and relative paths."
  - "Create, copy, move, rename and delete files and folders safely from the shell."
  - "Use wildcards and tab completion; read files with cat, less, head and tail."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The log folder from the courier server

I have copied a month of logs from the courier integration server into a folder for you: about 5,000 lines across many files. The web interface we usually use is down. This week you learn to work through them from the shell. Start by organising them.

## Concept

**Where am I?** The shell always has a **current directory**. `pwd` prints it; `cd` changes it.

- **Absolute path** starts at the root: `/home/aminata/LIL/CC/W03`.
- **Relative path** starts from where you are: `logs/2027-02`, `..` (parent), `.` (here), `~` (your home).

**Core commands** (bash; PowerShell has aliases for many of them)

| Task | Command |
|---|---|
| List | `ls -lh` (`-a` for hidden files) |
| Change folder | `cd path`, `cd ..`, `cd ~`, `cd -` (back) |
| Make folder | `mkdir -p a/b/c` |
| Copy | `cp file dest/`, `cp -r folder dest/` |
| Move or rename | `mv old new` |
| Delete | `rm file`, `rm -r folder` (no Trash: gone) |
| View | `cat` (short), `less` (long; q quits, / searches), `head -n 20`, `tail -n 20`, `tail -f` (follow) |
| Count | `wc -l file` |
| Tree | `tree -L 2` |

**Wildcards:** `*` any characters, `?` one character, `[0-9]` a range. `ls courier-2027-02-*.log` lists all February logs. **Tab** completes names; press it often, it prevents typos.

**Safety:** `rm` does not use the Trash. Before deleting with a wildcard, run the same pattern with `ls` first. Never run `rm -rf` on a path you have not read twice. Quote names with spaces: `"Delivery notes"`.

**Visual:** the step-through "Paths as a map" shows the same file reached by an absolute path, a relative path, and `..` steps, with the current directory highlighted.

## Watch it done

```bash
cd ~/LIL/CC/W03/courier-logs
ls | head
ls *.log | wc -l
mkdir -p by-month/2027-01 by-month/2027-02
ls courier-2027-01-*.log          # check first
mv courier-2027-01-*.log by-month/2027-01/
tail -n 5 by-month/2027-01/courier-2027-01-31.log
```

## Lab

1. Run `lil-check seed cc-w03`. It creates `CC/W03/courier-logs/` with about 5,000 invented log lines across 61 files (January and February 2027, application and error logs, a few misnamed files).
2. Organise them into `by-month/YYYY-MM/` and `errors/` folders using `mkdir`, `mv` and wildcards only. Check each wildcard with `ls` before moving.
3. Rename the three misnamed files to the pattern `courier-YYYY-MM-DD.log` (read their first line to find the date).
4. Record every command you ran in `CC/W03/commands-m1.txt` (bash `history` helps).
5. Run `lil-check cc-w03-m1`.

## Your variation

A colleague ran `rm -rf / home/kfl/old` (note the space). Explain what that space means and what the command would try to do.

## Check

Answer the questions in this Mission's check.

## Workplace note

Servers usually have no graphical desktop: administrators connect by SSH and work entirely in the shell. Being calm and precise at the command line, and checking before destructive commands, is one of the clearest signs of a reliable technician.
