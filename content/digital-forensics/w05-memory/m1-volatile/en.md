---
id: m1-volatile
lang: en
title: "Volatile data and why memory matters"
minutes: 120
outcomes:
  - "Explain what lives in memory."
  - "Describe memory acquisition."
  - "Reason about volatile evidence."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Capture evidence that vanishes

A running system's memory holds evidence that disappears the moment it's powered off — running processes, network connections, decrypted data, even passwords and keys. Learn what lives in volatile memory, why it's uniquely valuable, and how it's acquired before it's lost.

## Concept

**Volatile memory (RAM)** holds the live state of a running system: **running processes** (including malware that never touched disk), **network connections**, **decrypted data** (that's encrypted on disk), **command history**, injected code, and sometimes **credentials and keys**. All of this **vanishes on shutdown** — which is why the order of volatility matters (capture the most fleeting evidence first) and why a first responder may need to **acquire memory before powering off** (W1's volatile-data point). Memory forensics can reveal things disk forensics never will: a fileless malware running only in RAM, the decrypted contents of an encrypted system, the actual network activity at the moment of capture. Understanding what memory holds and how to capture it is a distinct, powerful forensic capability.

## Watch it done

Fatmata explains the stakes: power off the compromised machine and you lose the running malware, the live connections, and the decryption keys — evidence disk forensics can never recover. 'Memory is the live crime scene,' she says. 'Capture it before shutdown or it's gone forever. Some evidence exists only in RAM.'

## Lab

1. Explain what evidence lives in volatile memory (processes, connections, decrypted data, keys).
2. Explain the order of volatility and why memory is captured before shutdown.
3. Describe how a memory image is acquired.
4. Commit the explainer.

## Your variation

Give one example of evidence that exists only in memory and would be lost entirely if the machine were powered off first.

## Workplace note

Understanding volatile memory — what it holds and why it must be captured before shutdown — is essential: it's evidence disk forensics can never recover, including fileless malware and decrypted data. Knowing to preserve it is a decisive first-responder judgement.
