---
id: m1-shell-fluency
lang: en
title: "Shell fluency: navigate, inspect, pipe"
minutes: 90
outcomes:
  - "Move around a Linux system confidently."
  - "Inspect processes, files and logs."
  - "Combine commands with pipes."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Get fluent where servers live

Everything in ops happens on Linux. Get genuinely fluent: navigate the filesystem, inspect running processes and logs, and chain commands with pipes to answer real questions about a machine's state. No GUI.

## Concept

Operations runs on the command line because servers have no desktop. The core skills: move and inspect (cd, ls, find, cat, less, tail -f), understand processes (ps, top, kill), read logs, and — the multiplier — **pipe** commands together (grep, sort, uniq, wc, awk) so small tools combine into answers: 'how many errors in the log in the last hour?' is one pipeline. You learn by doing real inspection tasks, not memorising flags.

## Watch it done

Mohamed tails a service log, pipes it through grep for errors, sorts and counts them by type, and finds the top error in one line. He checks what's eating CPU with top, finds the process, and reads its open files. 'The shell is how you see and fix a running system,' he says.

## Lab

1. Practise navigation, file inspection and process inspection on a Linux machine (or WSL/VM).
2. Write pipelines that answer real questions (top errors in a log, biggest files, busiest process).
3. Record the questions and the one-line commands that answer them.
4. Commit a cheat-sheet of your most useful pipelines.

## Your variation

Add three pipelines of your own that answer questions you actually had to figure out — real usage beats textbook examples.

## Workplace note

Shell fluency is the floor for all of ops. An engineer who can interrogate a live machine in seconds fixes incidents fast; one who can't is lost the moment the GUI is gone.
