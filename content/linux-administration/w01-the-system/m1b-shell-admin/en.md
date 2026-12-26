---
id: m1b-shell-admin
lang: en
title: "The shell for administration"
minutes: 90
outcomes:
  - "Use the shell to inspect a system."
  - "Read and edit config files."
  - "Get help from man pages."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Work the system from the command line

Servers are administered from the shell. Build the everyday fluency: inspect the system's state, read and carefully edit configuration files, and use the built-in documentation (man pages) so you can learn any command on the spot.

## Concept

A sysadmin lives in the shell. The core habits: **inspect** the system (who's logged in, what's running, disk and memory, uptime), **read and edit config** (safely — back up before you change, understand a setting before you flip it), and **get help** from man pages (`man`, and knowing how to read a man page's synopsis and options). The last is the multiplier: you don't memorise every command, you learn to look them up precisely. Careful config editing — back up, change one thing, understand it — is a discipline that prevents the self-inflicted outages that plague careless admins.

## Watch it done

Sorie checks a system's state with a handful of commands, then needs to change a service's config: he copies the file first, reads the man page for the setting, changes one line, and knows how to revert. 'Back up, understand, change one thing,' he says. 'And `man` is your friend — nobody memorises everything.'

## Lab

1. Inspect a Linux system's state (users, processes, disk, memory, uptime).
2. Read and carefully edit a config file (back up first; understand the setting).
3. Use man pages to learn a command you didn't know.
4. Commit a note of the commands and the safe-edit discipline.

## Your variation

Document your 'before editing any config' checklist (back up, understand, change minimally, know how to revert).

## Workplace note

Shell fluency plus the discipline of careful config editing is the daily reality of system administration. It's also what separates admins who fix systems from those who break them with careless changes.
