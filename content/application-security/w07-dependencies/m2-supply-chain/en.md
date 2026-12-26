---
id: m2-supply-chain
lang: en
title: "Supply-chain security and SBOM"
minutes: 120
outcomes:
  - "Explain supply-chain risk."
  - "Produce and use an SBOM."
  - "Apply supply-chain defences."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Secure the whole supply chain

Dependency vulnerabilities are one part of a bigger problem: software supply-chain security. Learn the broader risks (compromised packages, build tampering), how a Software Bill of Materials (SBOM) helps, and the key defences — producing an SBOM for a practice app.

## Concept

**Supply-chain security** is about trusting everything that goes into your software: not just known-vulnerable dependencies, but **compromised or malicious packages** (typosquatting, hijacked maintainers), tampering in the **build pipeline**, and unverified artifacts — attacks that have hit major projects. Key defences: **pin and verify** dependencies (exact versions, integrity hashes — matching this platform's own rule), use **trusted sources**, and maintain an **SBOM (Software Bill of Materials)** — a complete inventory of what's in your software, so when a vulnerability or compromise is announced you can instantly tell whether you're affected. You produce an SBOM for a practice app and apply pinning/verification.

## Watch it done

Hawa produces an SBOM for the practice app — a full inventory of every component and version — and pins dependencies to exact, integrity-verified versions. 'When the next big package compromise is announced,' she says, 'the SBOM tells me in seconds whether we're affected, and pinning means our build can't silently pull a tampered version. That's supply-chain defence.'

## Lab

1. Explain supply-chain risks beyond known vulnerabilities (malicious packages, build tampering).
2. Produce an SBOM for a practice app (inventory of components and versions).
3. Apply pinning and integrity verification of dependencies.
4. Commit the SBOM and a note on how it and pinning defend the supply chain.

## Your variation

Explain how an SBOM turns a scary 'is package X vulnerable?' announcement into a quick, definite answer.

## Workplace note

Supply-chain security is an increasingly critical, high-profile area after major real-world attacks. Being able to produce an SBOM and apply pinning/verification is exactly the capability organisations now need to manage supply-chain risk.
