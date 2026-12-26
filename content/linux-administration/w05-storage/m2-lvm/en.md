---
id: m2-lvm
lang: en
title: "LVM: flexible storage management"
minutes: 150
outcomes:
  - "Explain LVM concepts."
  - "Create and extend logical volumes."
  - "Grow storage without downtime."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Manage storage that can grow

Fixed partitions are inflexible; real servers use LVM. Learn Logical Volume Management — physical volumes, volume groups, logical volumes — and do the thing LVM is loved for: extend a volume to add space, online, without rebuilding.

## Concept

**LVM** adds a flexible layer over disks: **physical volumes** (disks/partitions) join into a **volume group** (a pool of space), carved into **logical volumes** (which you format and mount like partitions). The payoff: you can **extend** a logical volume (and grow its filesystem) while it's in use, add more disks to the pool, and snapshot volumes — flexibility fixed partitions can't offer. The classic win is handling a volume that's filling up: add space to the pool and grow the volume online, no downtime, no rebuild. LVM is standard on servers precisely because storage needs change and downtime is expensive.

## Watch it done

Sorie sets up LVM, then a volume starts filling. He adds a disk to the volume group, extends the logical volume, and grows the filesystem — all while it's mounted and in use, zero downtime. 'Try that with a fixed partition,' he says. 'LVM is why servers can grow their storage without an outage. It's standard for a reason.'

## Lab

1. Set up LVM: create a physical volume, volume group and logical volume; format and mount it.
2. Extend the logical volume and grow its filesystem online (while mounted).
3. Explain the PV/VG/LV model and the flexibility it gives.
4. Commit a note and the commands you used.

## Your variation

Explain how an LVM snapshot works and one good use for it (e.g. a consistent backup point).

## Workplace note

LVM is standard on Linux servers because storage needs change and downtime is costly. Being able to manage and grow LVM storage online is a core, practical admin skill that prevents storage from becoming an outage.
