---
id: m1-storage
lang: en
title: "Disks, partitions and filesystems"
minutes: 120
outcomes:
  - "Understand disks, partitions and filesystems."
  - "Mount and inspect storage."
  - "Check disk usage and health."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Understand where data lives

Storage problems — a full disk, a failed mount — take servers down. Learn how disks, partitions and filesystems work, how to mount and inspect storage, and how to find and fix the classic 'disk full' emergency.

## Concept

Storage has layers: a **disk** (or virtual disk) is divided into **partitions**, each formatted with a **filesystem** (ext4, xfs...) and **mounted** into the directory tree at a mount point. You inspect it (`lsblk`, `df` for free space, `du` for what's using space) and configure persistent mounts (fstab). The most common storage emergency is a **full filesystem** — a server misbehaves, and you must find what's filling it (often runaway logs) and free space safely. Understanding the disk→partition→filesystem→mount chain lets you reason about and fix storage instead of panicking when `df` shows 100%.

## Watch it done

Sorie gets a 'server misbehaving' alert, runs df — a filesystem is 100% full. He uses du to find a runaway log filling /var, truncates it safely and sets up rotation. 'Disk full is a classic,' he says. 'df to see it, du to find it, fix the cause not just the symptom. Know the storage layers and it's a ten-minute fix, not a crisis.'

## Lab

1. Explain the disk -> partition -> filesystem -> mount chain; inspect storage with lsblk/df/du.
2. Mount a filesystem and configure a persistent mount (fstab).
3. Diagnose and resolve a 'disk full' situation (find what's filling it; fix the cause).
4. Commit a note on storage layers and your disk-full fix.

## Your variation

Explain why a process can keep a deleted file's space used until it's restarted — a classic disk-full gotcha.

## Workplace note

Understanding storage and handling the disk-full emergency are essential admin skills — storage problems are among the most common causes of server trouble, and knowing the layers turns a crisis into a routine fix.
