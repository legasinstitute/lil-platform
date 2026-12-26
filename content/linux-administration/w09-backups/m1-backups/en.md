---
id: m1-backups
lang: en
title: "Backups done right: the 3-2-1 rule and testing"
minutes: 150
outcomes:
  - "Design a backup strategy."
  - "Implement automated backups."
  - "Verify backups by restoring."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Make data survive disaster

A backup you haven't restored is a hope, not a backup. Design and implement a real backup strategy for KFL data — following the 3-2-1 rule — and, crucially, prove it works by actually restoring from it.

## Concept

Good backups follow principles. The **3-2-1 rule**: at least 3 copies, on 2 different media, 1 off-site — so no single failure (disk, machine, site, ransomware) loses everything. Backups must be **automated** (W7 scheduling + verification) and cover the **right data** (databases need a proper dump, not just copying live files; application data, configs). But the non-negotiable rule is **testing restores**: untested backups fail exactly when you need them (corrupt, incomplete, or un-restorable). So you **restore from your backup** and verify the data is intact. A backup regime without tested restores is a disaster waiting to be discovered.

## Watch it done

Sorie backs up the KFL database (a proper dump, not copied files) and configs, automated and off-site, following 3-2-1. Then the key step: he restores to a fresh system and confirms the data is all there and correct. 'Now it's a backup,' he says. 'Before I restored it, it was just a file I hoped was good. Untested backups fail when you need them most.'

## Lab

1. Design a backup strategy for KFL data following the 3-2-1 rule.
2. Implement automated backups covering the right data (proper database dump, configs, app data).
3. Test it: restore from the backup and verify the data is intact.
4. Commit the backup setup and a restore-verification report.

## Your variation

Explain why copying a live database's files isn't a safe backup, and what to do instead (a consistent dump/snapshot).

## Workplace note

Backups with tested restores are the difference between a recoverable incident and a catastrophe. The discipline of actually restoring — which most people skip — is what makes a backup real, and it's a defining mark of a serious admin.
