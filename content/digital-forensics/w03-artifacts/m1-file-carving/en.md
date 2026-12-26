---
id: m1-file-carving
lang: en
title: "File carving and recovering data without a filesystem"
minutes: 120
outcomes:
  - "Carve files from raw data."
  - "Use file signatures."
  - "Recover data the filesystem lost."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Recover files from the raw bytes

Sometimes the filesystem is damaged or the file is deleted and its record gone — but the data is still there. Learn file carving: recovering files from raw data by their signatures, without relying on filesystem metadata.

## Concept

**File carving** recovers files by recognising their content, not their filesystem entry. Many file types have distinctive **signatures** (magic bytes) at the start (and sometimes end) — a JPEG, a PDF, a ZIP each begin with known bytes. A carver scans raw data (unallocated space, a damaged image, a memory dump) for these signatures and extracts the files between them, even when the filesystem has no record of them. This recovers evidence that metadata-based recovery can't — deleted files whose directory entries are gone, data from corrupted media. It's a key technique for getting evidence out of the raw bytes when the filesystem won't help.

## Watch it done

Fatmata runs a carver over unallocated space from the practice image: it finds JPEGs and a PDF by their signatures — files with no filesystem record, recovered straight from the raw bytes. 'The filesystem forgot them, but the data's still there,' she says. 'Carving reads the content itself. It recovers what metadata-based recovery can't.'

## Lab

1. Explain file carving and file signatures (magic bytes).
2. Carve files from raw data (unallocated space or a sample) by their signatures.
3. Recover files that have no filesystem record.
4. Commit the carved files and a note on how carving works and its limits.

## Your variation

Explain one limitation of carving (e.g. fragmented files) and why it sometimes recovers partial or corrupt files.

## Workplace note

File carving recovers evidence from the raw bytes when the filesystem can't help — deleted files with no metadata, data from damaged media. It's a key forensic technique for getting at evidence others would miss.
