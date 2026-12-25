---
id: m1-backups-and-updates
lang: en
title: "Backups and updates for everyday life"
minutes: 90
outcomes:
  - "Back up a phone's photos, contacts and chats, and a laptop's files."
  - "Explain ransomware and why offline backups and updates defeat it."
  - "Keep phones, laptops, routers and apps updated."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** Ransomware at the clearing agent's office

Our clearing agent's office was hit by ransomware: every file encrypted, a demand for payment. They had a backup, on a USB drive permanently plugged into the same computer, so it was encrypted too. Their router had not been updated for five years. Our families and small businesses are just as exposed. Help me make backups and updates simple.

## Concept

**Ransomware** encrypts your files and demands payment for the key. Paying does not guarantee recovery and funds crime. The real defence is a backup the ransomware cannot reach, plus updates that close the holes it uses to get in.

**Backups (3-2-1, Digital Essentials Week 2)**

- **Phone**: photos and contacts to Google Photos/Google account (Android) or iCloud (iPhone); WhatsApp chat backup (**Settings > Chats > Chat backup**), with end-to-end encrypted backup turned on if available.
- **Laptop**: files to an external drive that is **unplugged after each backup**, plus a cloud copy with version history.
- **Test a restore** monthly.

**Updates**

- Phone system and apps: automatic.
- Laptop: automatic updates on; restart when asked.
- **Router**: often forgotten. Log in to its admin page (address on the label), update the firmware if offered, change the default admin password, and replace routers that no longer receive updates.
- Anything **end-of-life** (no more security updates, such as old Windows versions or old phones) should be replaced or kept away from sensitive tasks.

**Visual:** the interactive "Ransomware day" lets you choose backup and update settings, then runs an attack and shows which files survive.

## Watch it done

Ibrahim helps his sister's tailoring shop: turns on Google Photos backup and WhatsApp chat backup on her phone, sets the shop laptop to back up weekly to an external drive she unplugs and takes home, logs into the router (admin address on the sticker), changes the default password, updates firmware, and notes the router's end-of-support date.

## Lab

1. Back up your phone (photos, contacts, chats) and your laptop's important files using a method from the Concept. Record method and date in `OS/W04/backup-record.yaml`.
2. Unplug any always-connected backup drive, or record why it must stay connected.
3. Check update status on your phone, laptop and home router. Record version or "up to date", and whether the router's default admin password is changed (yes/no only).
4. Restore one test file or photo from your backup.
5. Run `lil-check os-w04-m1`.

## Your variation

A shop owner says: "If ransomware hits, I'll just pay." Give him two reasons that is a bad plan and the one thing he should do this week.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: set up a working backup for your phone and laptop (one copy offline), confirm auto-updates everywhere including the router, test a restore, and explain why offline backups + updates defeat ransomware.

## Workplace note

Organisations protect against ransomware with offline or immutable backups, tested restores, fast patching, MFA on remote access and limited admin rights. Many will not pay ransoms, and paying sanctioned groups can be illegal in some countries.
