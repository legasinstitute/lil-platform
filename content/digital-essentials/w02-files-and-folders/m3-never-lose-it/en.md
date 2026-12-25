---
id: m3-never-lose-it
lang: en
title: "Never lose it: backup and sharing"
minutes: 150
outcomes:
  - "Apply the 3-2-1 backup rule."
  - "Back up a folder to external storage and restore a file from it."
  - "Share a cloud file with the right person and the right permission."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** The laptop that was stolen from the bus

Mohamed's laptop was stolen on the bus to Bo yesterday. Four months of delivery records were only on that laptop. I never want this again. Please set up a backup routine for the front-desk laptop, prove you can restore from it, and show me how to share the delivery records with the Bo depot without giving them the whole drive.

## Concept

A **backup** is a second copy kept somewhere else. If a file exists in only one place, you do not really have it.

**The 3-2-1 rule:**

- **3** copies of important files: the original and two backups;
- on **2** different kinds of storage, for example the laptop and a USB drive;
- **1** copy in another place, for example the cloud or another office.

A backup you have never restored from is a hope, not a backup. **Test a restore** every month.

**Why the pros now say 3-2-1-1-0.** The 3-2-1 rule dates from about 2005, before ransomware. Modern attackers **hunt the backups first** — they delete shadow copies and encrypt any backup they can reach over the network — so a backup that is always connected is not safe. The enterprise standard has grown to **3-2-1-1-0**: the extra **1** is one copy that is **offline, air-gapped or immutable** (unreachable and unchangeable, so ransomware cannot touch it), and the **0** means **zero recovery errors** — you have actually test-restored and confirmed it works. Two numbers worth knowing that go with this: **RPO** (recovery point objective) is how much data you can afford to lose, set by how often you back up; **RTO** (recovery time objective) is how long you can afford to be down while you restore. A daily backup means an RPO of up to one day of lost work — which is exactly the gap that cost KFL four months of records.

**Sync is not backup.** A synced cloud folder copies every change, including deletions and files scrambled by ransomware. Use cloud services with **version history**, which lets you go back to an older version, and still keep one copy that is not synced.

**Sharing in the cloud** gives other people access without sending copies. Choose two things every time:

- **Who:** specific people (best), anyone in the organisation, or anyone with the link (only for public material).
- **What they can do:** **viewer** (read), **commenter**, or **editor** (change and delete). Give the least access that does the job.

**Visual:** the interactive "3-2-1 board" lets you place copies on laptop, USB drive and cloud, then throws events at them (theft, fire, ransomware, a deleted file) and shows which copies survive.

## Watch it done

Mariama backs up the front-desk laptop on Windows 11:

1. She plugs in the office USB drive and opens File Explorer.
2. She copies `Documents\KFL` to the drive into a folder named `backup_2027-01-22`.
3. To test the restore, she deletes one invoice from a copy on her desktop, then copies it back from the USB drive and opens it. It works.
4. She writes the date in the backup log taped inside the cupboard.

Then she shares the delivery notes folder in KFL's cloud drive: **Share**, types the Bo depot manager's email address, sets **Viewer**, unticks "notify" only if she will message him herself, and clicks **Send**. She never chooses "anyone with the link" for business records.

On Ubuntu, she can use **Backups** (Déjà Dup), which runs on a schedule and can restore single files.

## Lab

1. Write a 3-2-1 plan in `W02/backup-plan.md` for KFL's front-desk laptop: where each copy lives and how often it is made.
2. Back up `Documents/LIL/W02/KFL` to a USB drive or second disk into `backup_YYYY-MM-DD`. If you have no USB drive, use the second folder your Lab Kit created at `LIL/W02/pretend-usb`, and say so in your log.
3. Delete one file from `KFL`, restore it from the backup and open it.
4. Start a backup log `W02/backup-log.csv` with columns: date, what was backed up, where, restore tested (yes or no).
5. In any cloud drive you already use (or the LIL practice drive described in your Lab Kit), share one test file with a classmate or with your own second email address as **viewer**. Then change it to **editor** and back to **viewer**. Screenshot the sharing settings.
6. Run `lil-check w02-m3`.

## Your variation

The Bo depot manager asks for "edit access to the whole KFL drive so it's easier". Write a reply of three or four sentences that gives him what he needs and no more.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: build and prove a 3-2-1 backup routine for the front-desk laptop (restore-tested), and share the delivery records with the Bo depot at the least privilege that does the job — what Mariama asked for after the theft.

## Workplace note

Companies usually back up servers and cloud drives centrally, but not files saved only on a laptop's desktop. Save work where the company backs it up. Data protection laws, including the GDPR in Europe, expect personal data to be shared only with people who need it; "anyone with the link" on a file with customer names can be a reportable breach.
