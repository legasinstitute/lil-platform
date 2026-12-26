---
id: m1-permissions
lang: en
title: "Permissions, ownership and the permission model"
minutes: 120
outcomes:
  - "Read and set file permissions."
  - "Explain the user/group/other model."
  - "Reason about permission security."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Control who can do what

Linux security starts with permissions. Learn the permission model — user/group/other, read/write/execute, ownership — and set permissions correctly on files and directories, understanding the security implications of each choice.

## Concept

Every file has an **owner**, a **group**, and permission bits for **user/group/other** — read, write, execute (with distinct meanings for directories: execute = enter, read = list). You read them (`ls -l`), set them (`chmod`, numeric and symbolic), and set ownership (`chown`). The security stakes are real: a world-writable config, a private key readable by others, or an over-permissive directory are classic vulnerabilities. Special bits (setuid, sticky) matter too. Understanding and correctly setting permissions is the first and most fundamental layer of Linux security — most local privilege problems trace back to wrong permissions.

## Watch it done

Sorie shows a private key readable by everyone — a serious problem — and fixes it to owner-only. He explains directory execute vs read, sets a shared directory's group permissions correctly, and points out a world-writable file as a vulnerability. 'Permissions are the foundation of Linux security,' he says. 'Get them wrong and nothing above them is safe.'

## Lab

1. Read file/directory permissions and ownership with ls -l and explain each field.
2. Set permissions correctly with chmod (numeric and symbolic) and ownership with chown.
3. Identify and fix an insecure permission (e.g. world-readable key, world-writable file).
4. Commit a note explaining the model and your fixes.

## Your variation

Explain what execute means on a directory vs a file, and why a readable-but-not-executable directory behaves oddly.

## Workplace note

Correct permissions are the foundation of Linux security and a daily admin task. Most local security problems — exposed keys, tampered configs, privilege issues — come down to permissions set wrong.
