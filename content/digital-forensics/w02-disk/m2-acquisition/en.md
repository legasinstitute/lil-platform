---
id: m2-acquisition
lang: en
title: "Disk acquisition and imaging"
minutes: 150
outcomes:
  - "Acquire a forensic disk image."
  - "Verify the image's integrity."
  - "Mount and examine an image safely."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Make a sound forensic image

Acquire a forensic disk image the right way: make a bit-for-bit image of sample media, verify its integrity with hashing, and examine it read-only — the acquisition step that every disk investigation depends on.

## Concept

A **forensic image** is a bit-for-bit copy of storage media (not a file copy — it captures everything, including deleted data, slack and unallocated space). You acquire it with imaging tools (dd, dcfldd, or forensic formats like E01), **hash it** during acquisition so you can prove the image faithfully matches the source, and then examine the image **read-only** (so analysis never alters it) — often using a **write blocker** on real media to guarantee the source is untouched. This sound acquisition is non-negotiable: if the image isn't a verified, faithful, unaltered copy, nothing you find in it is defensible. You practise on sample media/images.

## Watch it done

Fatmata images sample media bit-for-bit, hashing as she goes, and verifies the image hash matches the source. She mounts it read-only to examine it. 'Bit-for-bit, so deleted data and slack come too; hashed, so it's provably faithful; read-only, so I never change it,' she says. 'Get acquisition right and everything you find stands up.'

## Lab

1. Acquire a bit-for-bit forensic image of sample media (dd/dcfldd or E01).
2. Hash during acquisition and verify the image matches the source.
3. Mount/examine the image read-only (and explain the role of a write blocker).
4. Commit the acquisition record, hashes and verification.

## Your variation

Explain why a bit-for-bit image is different from (and better for forensics than) copying the files.

## Workplace note

Sound disk acquisition — bit-for-bit, hashed, read-only — is the foundation every disk investigation stands on. An image that's faithful and provably unaltered makes findings defensible; a sloppy copy ruins the case before analysis starts.
