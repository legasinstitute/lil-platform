---
id: m1b-chain-custody
lang: en
title: "Evidence handling and chain of custody in practice"
minutes: 90
outcomes:
  - "Hash and verify evidence integrity."
  - "Maintain a chain-of-custody record."
  - "Work without altering the original."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Handle evidence so it holds up

Put the principles into practice: take a piece of sample evidence, hash it to prove integrity, make and verify a working copy, and maintain a chain-of-custody record — the mechanics that make every later analysis defensible.

## Concept

The mechanics of sound handling: **cryptographic hashing** (compute a hash of the evidence; if the hash matches later, the data is unchanged — this proves integrity), **working on verified copies** (acquire a bit-for-bit copy, confirm its hash matches the original, and analyse the copy so the original is untouched), and a **chain-of-custody record** (a log of who handled the evidence, when, and what they did). This is the discipline that underlies every forensic task: before you analyse anything, you establish that your copy is faithful and that you can account for it. Skip it and even correct findings become unusable.

## Watch it done

Fatmata hashes a sample image, copies it, and confirms the copy's hash matches the original — proof it's faithful. She logs the acquisition in a custody record and analyses only the copy. 'The hash is my proof nothing changed,' she says. 'The custody log is my proof of who touched it. Do this first, every time, or the rest doesn't count.'

## Lab

1. Take sample evidence and compute its cryptographic hash.
2. Make a working copy and verify its hash matches the original (faithful copy).
3. Start a chain-of-custody record (who, when, what action).
4. Commit the hashes, the verification and the custody record.

## Your variation

Explain what it means if the copy's hash does not match the original's, and what you'd do.

## Workplace note

Hashing, verified copies and chain of custody are the mechanics that make forensic work defensible. An investigator who does them reflexively produces findings that stand up; one who skips them undermines everything that follows.
