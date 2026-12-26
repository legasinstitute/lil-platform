---
id: m1-filesystem
lang: en
title: "The filesystem and how Linux is laid out"
minutes: 90
outcomes:
  - "Navigate the Linux filesystem hierarchy."
  - "Explain key directories."
  - "Find files and inspect the system."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Learn where everything lives

A sysadmin must know where everything on a Linux system lives. Learn the filesystem hierarchy — what /etc, /var, /home, /usr and the rest are for — and prove you can find any configuration, log or binary on a running system.

## Concept

Linux follows the **Filesystem Hierarchy Standard**: /etc holds system configuration, /var holds variable data (logs in /var/log, spool, caches), /home holds users' files, /usr holds most installed software, /bin and /sbin hold essential commands, /tmp is scratch, /proc and /sys expose the running kernel. Knowing this map means you can find any config, log or program by knowing its kind — the difference between an admin who navigates confidently and one who's lost. Everything in Linux is a file, including devices and kernel state, which is why this map is so powerful.

## Watch it done

Sorie needs a service's config and logs: he knows config is under /etc, logs under /var/log, and finds both in seconds without searching blindly. He reads a process's details straight from /proc. 'Know the map,' he says, 'and the whole system is navigable. You're never lost.'

## Lab

1. Explore and document the Linux filesystem hierarchy (/etc, /var, /home, /usr, /bin, /proc, etc.).
2. For each key directory, note what it holds and give a real example from the system.
3. Demonstrate finding a config, a log and a binary by knowing where its kind lives.
4. Commit a reference sheet of the hierarchy with your examples.

## Your variation

Add /proc and /sys examples (read a process's status, a kernel setting) to show that kernel state is also a file.

## Workplace note

Knowing the filesystem hierarchy cold is foundational to all system administration. It's what lets an admin find and fix anything on a system they've never seen, instead of searching blindly.
