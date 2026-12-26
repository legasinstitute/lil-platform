---
id: m2-secrets
lang: en
title: "Secrets management in applications"
minutes: 120
outcomes:
  - "Keep secrets out of code."
  - "Manage application secrets safely."
  - "Handle keys and config securely."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Keep application secrets safe

Hardcoded secrets are one of the most common and damaging mistakes. Learn to keep secrets — API keys, database passwords, signing keys — out of code and handle them safely in an application, fixing an app that leaks secrets.

## Concept

Application secrets (API keys, DB credentials, signing keys) must **never be in source code or committed to version control** — a secret in Git history is exposed even after removal (matching this platform's own rule). Instead: load them from the **environment** or a **secrets manager** at runtime, keep them out of logs and error messages, apply **least privilege** (a secret grants only what's needed) and plan **rotation**. You also scan for accidentally-committed secrets. You fix an app that has hardcoded or leaked secrets — moving them to safe runtime injection, scrubbing them from code/logs, and documenting where the real values live. This connects directly to the DevOps secrets practices, applied at the application level.

## Watch it done

Hawa finds an API key hardcoded in the source and a DB password in a committed config. She moves both to environment-injected secrets, scrubs them from code and logs, notes they must be rotated (since they were exposed), and adds secret-scanning. 'A secret in the code is a secret the whole world may have,' she says. 'Out of code, injected at runtime, least privilege, rotated if exposed.'

## Lab

1. Identify hardcoded/leaked secrets in an app (keys, passwords in code, config or logs).
2. Move them to safe runtime injection (environment or secrets manager); scrub from code and logs.
3. Apply least privilege and note rotation for any exposed secret; add secret-scanning.
4. Verify no secret remains in code/logs and commit.

## Your variation

Explain why removing a secret from the latest code isn't enough if it was ever committed, and what you must do instead.

## Workplace note

Keeping secrets out of code and handling them safely is one of the highest-leverage security practices — leaked secrets cause a large share of breaches. Knowing how to manage application secrets correctly protects every app you build.
