---
id: m2-backups-and-restore-test
lang: en
title: "Backups and a restore test (module proof)"
minutes: 240
outcomes:
  - "Explain the 3-2-1 backup rule."
  - "Read a backup job log and act on failures."
  - "Prove backups work with a restore test."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Do our backups actually work?

Nobody has tested a restore this year. Check the backup log (`backup-jobs.csv`), then restore March's invoice file from the finance backup and record it properly. This is your module proof.

## Concept

**3-2-1 rule**: at least **3** copies of data, on **2** different kinds of storage, with **1** copy off-site (or in the cloud). Add one **offline or immutable** copy against ransomware, which encrypts backups it can reach.

**Backup types**: full, incremental (changes since last backup), and versioned cloud sync (not a backup alone: deletions sync too).

**Monitoring**: read the job log daily. A job failing every night is urgent; one failing now and then needs investigation. "Destination full" means the backup disk needs space or a retention change.

**A backup is only proven by a restore.** Test regularly: pick a real file, restore it to a separate folder, compare it (open it, and compare its **SHA-256 hash** with the original if you have it), time the restore, and record the result.

Hashes: Windows `Get-FileHash file -Algorithm SHA256`; Linux/macOS `sha256sum file` or `shasum -a 256 file`.

**Restore record sections**: What was restored, Steps, Result (with the hash), Time taken, Issues found.

**Interactive:** 3-2-1 and the proof. The log says that all is well most of the time. Is KFL's invoice from March really safe?

## Watch it done

Ama filters the log for failed: hr-share has failed every night since 9 April with "destination full"; tracker-db fails every fourth night with "database locked". She opens a P2 for hr-share, extracts invoices-march.csv from the zip to a restore folder, hashes it, and opens it in Calc.

## Lab: module proof

1. Read `ITS/M8/backup-jobs.csv` and answer `backup-questions.md` in `ITS/M8/backup-answers.csv` (`question,answer`).
2. Restore `finance/invoices-march.csv` from `ITS/M8/backups/finance-2027-04-10.zip` into `ITS/M8/restored/invoices-march.csv`.
3. Write `ITS/M8/restore-record.md` with sections What was restored, Steps, Result (include the SHA-256), Time taken, Issues found.
4. Run `lil-check its-m8-m2`, then submit for tutor review.

## Your variation

Where are your own important files backed up? Restore one file from that backup today and note how long it took.

## Check

Answer the questions in this Mission's check.

## Workplace note

Many organisations discover their backups do not work during a ransomware attack. Support staff who test restores save the business.
