---
id: m2-users-sudo
lang: en
title: "Users, groups and sudo"
minutes: 120
outcomes:
  - "Manage users and groups."
  - "Configure sudo safely."
  - "Apply least privilege to access."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Manage who gets access

Administer access properly: create and manage users and groups, and configure sudo so people get exactly the privileges they need — no more — applying least privilege to a multi-user system.

## Concept

Access management is core admin work. You **create and manage users and groups** (add, modify, disable, set group membership), understanding that groups are how you grant access to many people at once (a 'developers' group owning a directory). **sudo** grants controlled privilege escalation — configured in sudoers to allow specific users specific commands, rather than handing out the root password. The principle throughout is **least privilege**: each user and each sudo grant should allow exactly what's needed and nothing more, so a compromised or mistaken account can do limited damage. Root is never used directly for daily work; sudo with minimal grants is.

## Watch it done

Sorie sets up a multi-user system: a 'devs' group owning the project directory, individual accounts in it, and sudo configured so devs can restart the app service but not become root. 'Groups grant access at scale, sudo grants privilege narrowly,' he says. 'Nobody gets more than their job needs. That's least privilege.'

## Lab

1. Create and manage users and groups; use a group to grant shared access.
2. Configure sudo to allow specific users specific privileges (not full root).
3. Apply least privilege: each account and grant has only what it needs.
4. Commit the setup and a note on your access decisions.

## Your variation

Set up a service account (no login, minimal privilege) for a background service, and explain why services shouldn't run as root or as a person.

## Workplace note

Managing users, groups and sudo with least privilege is fundamental admin and security work. Over-privileged access is one of the most common and dangerous misconfigurations in real systems.
