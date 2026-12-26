---
id: m2-users-packages-services-and-disks
lang: en
title: "Users, packages, services and disks"
minutes: 180
outcomes:
  - "Read user and group files."
  - "Check and update packages safely."
  - "Find failed services and full disks."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Health check on ACC-WS12

The Linux workstation in the warehouse has problems: printing fails and something is full. I collected outputs in `ITS/M4/system/`. Answer the System questions.

## Concept

**Users and groups**: `/etc/passwd` lists accounts as `name:x:UID:GID:full name:home:shell`. Human users usually have UID 1000 or more; lower numbers are system accounts. `/etc/group` lists groups and members; members of **sudo** can run commands as root. Check: `id username`, `getent group sudo`. A shared account in sudo is a red flag.

**Packages** (Ubuntu, Debian): `sudo apt update` refreshes lists; `apt list --upgradable` shows what can be updated; lines from `-security` are security fixes; `sudo apt upgrade` installs them. Other systems use `dnf` (Fedora) or Software Centre.

**Services** (systemd): `systemctl --failed` lists failed services; `systemctl status cups` shows why; `sudo systemctl restart cups` restarts it; `journalctl -u cups -n 50` shows its log. CUPS is the Linux printing service.

**Disks**: `df -h` shows use per mount point; anything above 90% needs action; `lsblk` shows disks and partitions.

**Interactive:** Reading /etc/passwd, and then the rest. Printing has stopped and nobody can save. Two files and two commands give the reason.

## Watch it done

Ama reads `df-h.txt`: `/srv/share` is at 96%: that explains failed saves. `systemctl-failed.txt` shows `cups.service` failed: that is the printing problem. She restarts CUPS, checks its log, and opens a ticket to clean the share.

## Lab

1. Read the files in `ITS/M4/system/` (not auth.log yet).
2. Answer the five System questions and write `ITS/M4/system-answers.csv` (`question,answer`).
3. Run `lil-check its-m4-m2`.

## Your variation

In WSL or Linux run `id`, `df -h` and `systemctl --failed` (systemd systems). Explain each output in a sentence.

## Check

Answer the questions in this Mission's check.

## Workplace note

A quick, structured health check (users, updates, services, disks) solves most Linux desktop tickets before anyone needs a specialist.
