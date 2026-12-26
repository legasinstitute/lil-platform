---
id: m2-phones-and-tablets
lang: en
title: "Phones and tablets"
minutes: 150
outcomes:
  - "Explain mobile device management (MDM)."
  - "Check devices against a mobile policy."
  - "Respond to a lost or stolen device."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Which phones can keep company email?

We are enforcing the mobile policy next month. Check the seven devices in `mobile-devices.csv` against `mobile-policy.md`. Report one finding per device.

## Concept

**MDM** (mobile device management, for example Microsoft Intune, Google endpoint management, open-source options) lets IT enrol phones and tablets, push email and apps, enforce settings and wipe company data. On personal phones (BYOD), use **app protection** or a work profile so only company data is managed.

**KFL policy checks**: supported OS (Android 12+, iOS 16+); screen lock; encryption; not rooted or jailbroken; synced in the last 30 days. Findings: `ok`, `old_os`, `no_screen_lock`, `not_encrypted`, `rooted`, `not_synced` (choose the most serious if several).

**Lost or stolen device**: the user reports immediately; IT locks the device, **wipes company data** (or the whole device if company-owned), revokes sessions and resets the password; record it as a security incident.

**Common mobile tickets**: email not syncing (password changed, MDM certificate expired), storage full, app updates, Wi-Fi certificates.

**Interactive:** Compliant or not?. Five phones want KFL's email. Five questions in a fixed order decide.

## Watch it done

Ama reads M4: Android 13, screen lock, encrypted, but rooted: rooted. Rooting removes the phone's security model; it cannot hold company email until restored.

## Lab

1. Read `ITS/M7/mobile-devices.csv` and `mobile-policy.md` (today: 12 April 2027).
2. Write `ITS/M7/mobile-findings.csv` (`id,finding`).
3. Run `lil-check its-m7-m2`.

## Your variation

Check your own phone: OS version, screen lock, encryption, and whether you could locate and wipe it if lost.

## Check

Answer the questions in this Mission's check.

## Workplace note

Phones hold email, chats and customer data. Support staff who manage them well prevent data breaches from a single taxi ride.
