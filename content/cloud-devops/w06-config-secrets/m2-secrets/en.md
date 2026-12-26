---
id: m2-secrets
lang: en
title: "Secrets: handle credentials without leaking them"
minutes: 150
outcomes:
  - "Keep secrets out of code and images."
  - "Use a secrets store / CI secrets."
  - "Rotate and least-privilege secrets."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Handle credentials safely

A leaked secret is one of the most damaging and common mistakes in software. Build safe secrets handling for a KFL app and pipeline: secrets never in code, images or logs; injected from a secrets store or CI secrets; least-privilege and rotatable.

## Concept

Secrets (passwords, API keys, tokens) are not config — they need stronger handling. Rules: **never** in code, images, or logs (a secret in Git history is exposed even after deletion — matching this project's own rule); inject them at run time from a **secrets store** (cloud secret manager, Vault) or **CI secrets**; grant **least privilege** (a secret should do only what it must); and **rotate** them so a leaked secret has a limited life. You also detect accidents: secret-scanning in CI and pre-commit (W2). This discipline is what stands between a company and a breach.

## Watch it done

Mohamed moves every credential out of the KFL app and pipeline into a secrets store / CI secrets, injected at run time, scoped to least privilege, and documents where the real values live (not in the repo — matching the project rule). He adds secret-scanning so an accidental commit is blocked. He greps the image and logs to prove no secret is present. 'No secret, anywhere, ever, in code or logs,' he says.

## Lab

1. Move every credential in a KFL app and pipeline out of code/images and into a secrets store or CI secrets.
2. Inject secrets at run time; document where the real values live (not in the repo).
3. Apply least privilege and describe a rotation plan.
4. Add secret-scanning; prove no secret appears in the image or logs. Commit the setup.

## Your variation

Write a short 'what to do if a secret leaks' runbook — the fast, correct response (rotate, audit, scan) that limits damage.

## Workplace note

Correct secrets handling — never in code, injected at run time, least-privilege, rotatable, scanned-for — is one of the highest-leverage security practices in all of ops. One leaked key can cost a company everything.
