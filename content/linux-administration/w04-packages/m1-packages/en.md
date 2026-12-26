---
id: m1-packages
lang: en
title: "Package management: install, update, understand"
minutes: 120
outcomes:
  - "Use the package manager."
  - "Understand dependencies and repositories."
  - "Keep a system updated safely."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Manage software the right way

Software on Linux comes from package managers, not random downloads. Learn to install, update, remove and query software with your distro's package manager, understand repositories and dependencies, and keep a system patched safely.

## Concept

A **package manager** (apt, dnf, etc.) installs software and its **dependencies** from trusted **repositories**, tracking what's installed so it can update and remove cleanly — far safer than downloading binaries from the web (which is how systems get malware and dependency chaos). You learn to install/remove/update, **query** (what's installed, what owns a file, what a package provides), and crucially **keep the system patched**: applying security updates promptly is one of the highest-impact things an admin does, since unpatched software is a leading breach cause. You also learn to update *safely* (know what's changing, especially on production).

## Watch it done

Sorie installs software via apt (with its dependencies resolved automatically), queries which package owns a config file, and applies pending security updates. 'Packages come from trusted repos, with dependencies handled and a record kept,' he says. 'And patching promptly closes the holes attackers walk through. Never curl-bash a binary from the web onto a server.'

## Lab

1. Install, update, remove and query software with your package manager.
2. Explain repositories and dependency resolution.
3. Apply security updates and explain why prompt patching matters.
4. Commit a note on safe package management.

## Your variation

Explain the risk of installing software by piping a web script to a shell, and what to do instead.

## Workplace note

Package management and prompt patching are fundamental admin tasks with outsized security impact. Unpatched software is one of the most common ways systems get breached, so doing this well matters enormously.
