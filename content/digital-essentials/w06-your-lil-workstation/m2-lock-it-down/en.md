---
id: m2-lock-it-down
lang: en
title: "Lock it down"
minutes: 180
outcomes:
  - "Set up a password manager, unique strong passwords and a passkey or second factor."
  - "Turn on the firewall, automatic updates and disk encryption where the device supports it."
  - "Harden a web browser and use a standard (non-administrator) account for daily work."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Bo laptop security before it leaves the office

That laptop will travel on the Bo highway twice a week. If it is stolen, I want the thief to get a piece of hardware and nothing else. Set it up so our data and accounts are safe, and write down what you did so IT can check it.

## Concept

What you are doing here has a professional name: **hardening** — configuring a machine to a secure baseline so there is less for an attacker to reach. Organisations do not invent these settings; they follow published baselines like the **CIS Benchmarks** (which also underpin standards such as ISO 27001, PCI DSS and HIPAA). Two ideas run through all of it. **Defense in depth**: never rely on one protection — layer them, so if one fails the others still hold (a thief gets past the screen lock, but disk encryption still stops them reading the files). **Least privilege**: give every account only the access it needs, so a mistake or a piece of malware can do as little as possible — which is exactly why you do daily work in a standard account, not an administrator one.

**Accounts**

- **A password manager** stores a different strong password for every account behind one master password. Use a passphrase of four or more random words for the master password. KeePassXC (offline) and Bitwarden (synced) are free.
- **Unique passwords**: when one site leaks, attackers try the same email and password everywhere else.
- **Passkeys and two-step verification** (MFA) stop most account takeovers even when a password leaks. A passkey uses your device's fingerprint, face or PIN instead of a password, and cannot be phished. LIL's own staff use passkeys.
- **Standard account for daily work.** Use an administrator account only to install or change system settings. Malware that runs in a standard account can do far less damage.

**Device**

- **Automatic updates** on (Week 1).
- **Firewall** on: Windows Security > **Firewall & network protection**; Ubuntu `sudo ufw enable`, check with `sudo ufw status`.
- **Disk encryption**: without it, anyone with the laptop can remove the drive and read every file, password or no password. Windows: **BitLocker** (Pro editions) or **Device encryption** (many Home devices), with the recovery key saved somewhere safe, not on the same laptop. Ubuntu: full-disk encryption is chosen during installation; if your machine was not installed with it, record that, and IT would reinstall before the laptop holds company data.
- **Antivirus**: Microsoft Defender is built into Windows; keep it on.
- **Screen lock** after 5 minutes (Week 1).

**Browser**

- Keep it updated; remove extensions you do not use or recognise.
- Turn on HTTPS-only mode (Firefox: Settings > Privacy & Security; Chrome: Settings > Privacy and security > Security > Always use secure connections).
- Block third-party cookies.
- Do not let the browser save passwords if you use a password manager; one place is easier to protect.

**Visual:** the interactive "Stolen laptop" lets you switch each protection on or off (screen lock, strong password, encryption, MFA, standard account) and then plays out a theft, showing what the thief can and cannot reach.

## Watch it done

Mariama secures her own laptop:

1. She installs KeePassXC, creates a database with a five-word passphrase, and moves her email password into it, changing it to a 20-character generated password.
2. On her email account she adds a passkey, then tests signing in on another device.
3. In Windows Security she confirms Firewall is on for all three network types and Defender has no alerts.
4. In **Settings > Privacy & security > Device encryption** she confirms encryption is on and checks that the recovery key is saved to the company IT record, not to a file on the laptop.
5. She creates a standard account for daily work and keeps the administrator account for installs only.

## Lab

Use your own LIL Workstation. Never record real passwords, recovery keys or codes in any file you submit: record only that the step is done.

1. Install your password manager (if you did not in Mission 1), create a master passphrase, and store at least your email and LIL account passwords, changing any that are reused.
2. Turn on a passkey or two-step verification on your email account and on your LIL account.
3. Confirm the firewall is on and automatic updates are on.
4. Check disk encryption status and turn it on if your device supports it. Store the recovery key safely offline. If not supported, record why.
5. Create a standard account for daily work if you use an administrator account now.
6. Harden your browser: HTTPS-only, third-party cookies blocked, unused extensions removed.
7. Fill in the security baseline record `W06/security-baseline.yaml` (yes / no / not supported, with notes; no secrets). Run `lil-check w06-m2`, which reads your machine's settings and compares them with your record.

## Your variation

Mariama wants all drivers to share one email password "so anyone can check the bookings". Write a short reply explaining the risk and proposing a better way.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: harden the workstation to the LIL baseline — password manager + unique passwords + MFA/passkey, firewall on, disk encryption, automatic updates, hardened browser, and daily work in a standard account — and record each control and its state (no secrets).

## Workplace note

What you configured is a small version of a corporate **security baseline**: the list of settings every company device must have, often enforced by device management tools and checked by audits such as ISO 27001 or Cyber Essentials. A lost laptop with encryption is an inconvenience; without it, it can be a reportable data breach.
