---
id: m3-access-project
lang: en
title: "Project: a secure multi-user server setup"
minutes: 150
outcomes:
  - "Design and build a multi-user access scheme."
  - "Enforce least privilege and auditing."
  - "Document the policy."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Set up access for a real team

Set up access on a KFL server for a real team: user accounts, groups mapped to roles, correct permissions on shared resources, least-privilege sudo, and a documented access policy — the way a real server is administered securely.

## Concept

This integrates the week into a real access setup. You map KFL's roles to **groups**, create **accounts** in them, set **permissions** on shared resources so each group can access what its role needs (and nothing else), configure **least-privilege sudo** per role, and — importantly — **document the policy** (who can do what and why) so access is deliberate and auditable, not ad hoc. You also think about the lifecycle (disabling a leaver's account). Access done right is the backbone of server security and a frequent audit focus; done wrong it's how breaches spread.

## Watch it done

Sorie sets up the KFL server: roles as groups, shared project dirs with correct group permissions, sudo grants per role (admins full within scope, devs restart services, read-only auditors), and a one-page access policy documenting it all. 'Deliberate, least-privilege, documented access,' he says. 'That's a server you can trust and audit.'

## Lab

1. Map KFL roles to groups and create accounts; set permissions on shared resources per role.
2. Configure least-privilege sudo per role.
3. Document the access policy (who can do what and why) and the leaver process.
4. Commit the setup and the policy.

## Your variation

Add a short audit: list every account, its group(s) and its sudo rights, and confirm none exceeds its role — the check an auditor would run.

## Workplace note

A deliberate, least-privilege, documented access setup is the backbone of secure server administration and a core audit requirement. Being able to design and document one shows real security-minded admin competence.
