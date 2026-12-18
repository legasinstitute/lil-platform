---
id: m1-security-hygiene-check
lang: en
title: "Security hygiene check"
minutes: 150
outcomes:
  - "Check endpoints for basic security controls."
  - "Explain why each control matters."
  - "Prioritise fixes."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Basic hygiene before the audit

The KFL SOC wants every endpoint to pass five basic checks before next month's audit. Here is the export (`endpoints.csv`). List every PC's issues.

## Concept

**Five basic controls** that stop most everyday attacks:
- **Antivirus/EDR on** (Microsoft Defender is built in): `av_off` is a finding.
- **Firewall on** for all profiles: `firewall_off`.
- **Updates within 30 days**: `updates_overdue`.
- **No local admin for normal users**: admin rights let malware install itself; `local_admin`.
- **Disk encryption** (BitLocker, FileVault, LUKS): protects data on lost or stolen devices; `no_encryption`. Keep recovery keys in the management system, never with the device.

**Prioritise**: fix what is exploited most and easiest first (AV off, firewall off, overdue updates), then admin rights, then encryption (which needs a recovery-key process).

**Report suspicious things** (strange emails, pop-ups asking for passwords, unknown USB sticks) to security; do not investigate malware yourself on a live machine. Isolate (unplug network) if asked by the SOC.

**Visual:** the checklist diagram "Five basic controls" shows each check and how to verify it on Windows, macOS and Linux.

## Watch it done

Ama reads ACC-03: antivirus on, firewall off, updated 6 days ago, user not admin, not encrypted: firewall_off and no_encryption. She turns on the firewall now and schedules BitLocker with the recovery key escrowed.

## Lab

1. Run `lil-check seed its-m8`. Read `ITS/M8/endpoints.csv`.
2. Write `ITS/M8/hygiene.csv` (`pc,issues`): issues separated by `;` from `av_off`, `firewall_off`, `updates_overdue`, `local_admin`, `no_encryption`, or `none`.
3. Run `lil-check its-m8-m1`.

## Your variation

Check the five controls on your own computer. Fix anything you safely can.

## Check

Answer the questions in this Mission's check.

## Workplace note

Basic hygiene prevents far more incidents than expensive tools. Support staff are the people who keep it in place every day.
