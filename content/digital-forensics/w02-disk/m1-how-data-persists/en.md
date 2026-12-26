---
id: m1-how-data-persists
lang: en
title: "How data persists and 'deleted' isn't gone"
minutes: 120
outcomes:
  - "Explain how filesystems store and delete data."
  - "Describe where recoverable data hides."
  - "Reason about data persistence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Understand where evidence lives on disk

Forensics depends on knowing that deleted doesn't mean gone and that data lingers in many places. Learn how filesystems store, delete and leave traces of data — so you know where recoverable evidence hides on a disk.

## Concept

When a file is 'deleted', most filesystems just mark its space as free — the **data stays** until something overwrites it, which is why deleted files are often recoverable. Beyond that, data persists in **slack space** (unused space in allocated blocks), **unallocated space** (previously-used, not yet overwritten), filesystem **metadata** (timestamps, file records), **journals**, and more. Understanding how a filesystem (NTFS, ext4) actually stores and removes data tells a forensic examiner **where to look** for evidence a user thought was gone. This is the conceptual foundation for everything in disk forensics: the disk remembers far more than the user interface shows.

## Watch it done

Fatmata explains why a 'deleted' file is often still there: the filesystem freed the pointer, not the data. She points to slack space and unallocated space as places data hides, and to metadata as a record of what existed. 'The user sees an empty recycle bin,' she says. 'The examiner sees everything that hasn't been overwritten yet. The disk remembers.'

## Lab

1. Explain how a filesystem stores files and what 'deletion' actually does.
2. Describe where recoverable data persists (slack space, unallocated space, metadata, journals).
3. Explain why deleted files are often recoverable and when they aren't.
4. Commit the explainer.

## Your variation

Explain what overwriting and wiping do, and why a securely-wiped file genuinely is gone (for the data, if not the metadata).

## Workplace note

Understanding data persistence — that deleted isn't gone and data lingers in many places — is the foundation of disk forensics. It's what tells an examiner where to find evidence a suspect believed was destroyed.
