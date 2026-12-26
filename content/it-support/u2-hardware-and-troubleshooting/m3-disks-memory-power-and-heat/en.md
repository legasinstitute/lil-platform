---
id: m3-disks-memory-power-and-heat
lang: en
title: "Disks, memory, power and heat"
minutes: 180
outcomes:
  - "Read the signs of failing disks, bad memory, weak power and overheating."
  - "Use SMART, memory tests, event logs and temperatures as evidence."
  - "Choose the right fix, and protect data first."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Seven sick PCs

Seven PCs came in this week with different complaints. I collected the evidence for each in `ITS/M2/cases/`. Tell me what is wrong with each one, and point to the evidence.

## Concept

**Failing disk**: slowness, freezes when saving, clicking sounds (HDD), files that will not open. Evidence: **SMART** values (Self-Monitoring, Analysis and Reporting Technology) such as Reallocated Sectors and Pending Sectors rising, overall status FAILING; disk errors in the event log. Fix: **back up immediately**, then replace. Tools: `smartctl -a` (smartmontools), CrystalDiskInfo, the vendor's tool.

**Bad memory (RAM)**: random crashes in different programs, blue screens with memory codes (MEMORY_MANAGEMENT), corrupted files. Evidence: Windows Memory Diagnostic or MemTest86 errors. Fix: reseat, then test modules one at a time and replace the faulty one.

**Power supply**: shut-downs under load (when devices are added), failure to start, burning smell. Evidence: total load above the PSU's watts, voltage rails out of range (12 V should stay within about 5%). Fix: a correctly sized, good-quality PSU; never open one.

**Overheating**: shut-downs or slowness after some time or in the afternoon, loud fans or none. Evidence: CPU temperatures in the 90s C, thermal throttling, a stopped fan, dust. Fix: clean (compressed air, outdoors), fix fans, improve airflow, cooler room.

**Driver problems**: start right after an update. Evidence: update history and repeated driver events (for example Event 4101). Fix: roll back the driver, then report or wait for a fixed version.

**Full disk**: everything slow, cannot save. Evidence: disk nearly 100% used. Fix: clean temporary files and old downloads, move archives, then set up a routine.

**Loose cable**: the simplest cause; always check physical connections first.

Mains power in many West African offices is unstable: a **UPS** (uninterruptible power supply) and surge protection prevent many "hardware" faults and lost work.

**Interactive:** Which fault?. Five PCs, five symptoms. Collect the evidence before you order a part.

## Watch it done

Ama opens PC-DSP-01: SMART shows 1520 reallocated sectors, 64 pending, status FAILING_NOW, and 37 bad-block events in two days. Temperature and RAM are fine. Cause: failing disk. First action: copy the user's data off today; then replace the disk.

## Lab

1. Read every file in `ITS/M2/cases/`.
2. Write `ITS/M2/diagnosis.csv` with columns `id,cause,evidence`. Causes: `failing_disk`, `bad_ram`, `power_supply`, `overheating`, `driver`, `full_disk`, `loose_cable`. In `evidence` quote the reading or log line that proves it.
3. Run `lil-check its-m2-m3`.

## Your variation

On your own computer, check disk health (CrystalDiskInfo on Windows, `sudo smartctl -a /dev/sda` on Linux, Disk Utility on macOS) and the current CPU temperature. Write what you find in `ITS/M2/my-health.md`.

## Check

Answer the questions in this Mission's check.

## Workplace note

Reading evidence instead of swapping parts at random saves money and data. "Back up first" is the habit that protects your users and your reputation.
