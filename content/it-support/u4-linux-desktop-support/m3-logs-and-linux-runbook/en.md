---
id: m3-logs-and-linux-runbook
lang: en
title: "Logs and the Linux runbook (module proof)"
minutes: 240
outcomes:
  - "Read auth and kernel logs."
  - "Spot brute-force attempts and out-of-memory kills."
  - "Write a Linux support runbook."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Someone is knocking

The warehouse workstation has SSH open and LibreOffice keeps closing. Read `auth.log`, answer the Logs questions, and write our Linux runbook: this is your module proof.

## Concept

**Logs**: `/var/log/auth.log` (Debian, Ubuntu; logons, sudo, SSH), `/var/log/syslog`, and the systemd journal (`journalctl`). Useful filters: `grep 'Failed password' /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -nr` counts failed SSH attempts per IP; `journalctl -k | grep -i 'out of memory'` finds kernel OOM kills.

**Brute force**: many "Failed password for invalid user admin" lines from internet addresses mean automated guessing. Response: do not expose SSH to the internet unless needed; use keys not passwords; install fail2ban; report to security (U8 and SOC).

**Out of memory**: when RAM runs out, the kernel kills a process (often the biggest, such as LibreOffice). Fix: fewer heavy programs, more RAM, or a swap file.

**Runbook sections**: New user, Software and updates, Services, Disk space, Logs, Remote help (SSH with consent, or screen sharing).

**Interactive:** Counting attackers. 12,000 lines in auth.log. Build one command, piece by piece, until the attacker stands on top.

## Watch it done

Ama counts failed passwords by IP: one internet address leads by far. She checks with the network team that port 22 is closed at the router, and finds the OOM line naming soffice.bin: the user had 40 large spreadsheets open.

## Lab: module proof

1. Read `ITS/M4/system/auth.log`.
2. Answer the three Logs questions in `ITS/M4/log-answers.csv` (`question,answer`).
3. Write `ITS/M4/linux-runbook.md` (300+ words) with sections: New user, Software and updates, Services, Disk space, Logs, Remote help.
4. Run `lil-check its-m4-m3`, then submit for tutor review.

## Your variation

In WSL or Linux run `journalctl -p err -b` (errors since boot). Pick one line and explain it.

## Check

Answer the questions in this Mission's check.

## Workplace note

Reading logs calmly and turning findings into action is the skill employers look for in junior Linux and SOC roles alike.
