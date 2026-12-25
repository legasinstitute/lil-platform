---
id: m1-install-what-you-can-trust
lang: en
title: "Install only what you can trust"
minutes: 150
outcomes:
  - "Download software only from official sources and verify a SHA-256 checksum."
  - "Install, update and remove software safely on Windows and Ubuntu."
  - "Install and verify the LIL Lab Kit used in every later course."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** New laptop for the Bo depot

The Bo depot gets a new laptop next week, and I want it set up properly from the start: only software we trust, nothing pirated, everything up to date, and a record of exactly what is on it. You are building it. Start with the software.

## Concept

**Where software comes from matters more than what it is.** Malware is most often installed by the user, from a fake download page, a "free" cracked copy, or a pop-up that says your computer needs a "driver".

Safe sources, in order:

1. The operating system's own store or package manager: **Microsoft Store** or **winget** on Windows; **App Center** or `apt` on Ubuntu. These check publishers and update automatically.
2. The publisher's **official website**, reached by typing the address or from a source you trust, not from an ad (Week 3).
3. Nothing else. No cracked software: it is illegal, unsupported, and a common way malware arrives.

**Checksums** prove a download is exactly the file the publisher released. The publisher lists a long code called a **SHA-256 hash**. You compute the hash of your download; if one character differs, the file was changed or damaged. Do not install it.

- Windows (PowerShell): `Get-FileHash .\file.exe -Algorithm SHA256`
- Ubuntu (Terminal): `sha256sum file.deb`

A **digital signature** goes further: it proves who published the file. Windows shows the verified publisher when you install; the LIL Lab Kit installer checks LIL's signature for you and refuses an unsigned or altered kit.

**Integrity vs authenticity.** A checksum proves **integrity** — the file is exactly the bytes the publisher released, not altered or corrupted in transit. A signature proves **authenticity** — *who* published it. You want both. This is the front line of **software supply-chain security**: a modern computer runs mostly other people's code, and one of the most effective attacks is not breaking in but getting you to *install* tampered software from a channel you trusted. The OS store or package manager is safest because it checks the publisher's signature for you, every time, automatically.

**Least software.** Every program is something to update and something an attacker can use. Install what the job needs, remove what it does not, and never install with administrator rights "just to make it work" unless you know why.

**Visual:** the step-through "Same name, different file" shows a real download and a tampered one side by side; they look identical until the hashes are compared.

## Watch it done

Mariama installs LibreOffice on the Bo laptop:

1. On Windows she opens Terminal and runs `winget install --id TheDocumentFoundation.LibreOffice`. winget downloads from the publisher and checks the hash itself.
2. For a tool that is not in winget, she opens the publisher's site, downloads the installer and the published SHA-256, then runs `Get-FileHash` and compares the two codes character by character (she pastes both into Find to be sure).
3. She removes the trial antivirus and three games that came with the laptop: **Settings > Apps > Installed apps > Uninstall**.
4. On Ubuntu the same is `sudo apt update`, then `sudo apt install libreoffice`, and `sudo apt remove` for what is not needed.

## Lab

This is the start of your course project: the LIL Workstation, the machine you will use in every later LIL course.

1. Install the LIL Lab Kit following the illustrated guide in your course page for your system (Windows 10/11 or Ubuntu 24.04). Before running it, compute the SHA-256 of the kit you downloaded and compare it with the hash on the LIL download page. Record both in `W06/install-log.md`.
2. Run `lil-check doctor`. It verifies the kit's signature and reports your machine against the LIL minimum (Week 1). Save its output as `W06/doctor-report.txt`.
3. Install from a store or package manager: a web browser (Firefox or Chrome), LibreOffice, a password manager (KeePassXC or Bitwarden), and VLC. Record name, version and source for each in the Software table of `W06/build-record.md`.
4. Download one tool from a publisher website (the course page names it), verify its checksum, then install it.
5. List every program installed on your machine (Windows: **Settings > Apps > Installed apps**; Ubuntu: `apt list --installed` for packages, App Center for apps). Remove at least two you do not need and record each in `W06/install-log.md` as `removed: NAME, because ...`.
6. Run `lil-check w06-m1`.

## Your variation

A driver wants to install a "free" copy of a paid accounting program from a USB stick a friend gave him. Write three sentences explaining the risk and offering a legal free alternative.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: install the tools the LIL Workstation needs from trusted sources only, verify one download with its SHA-256 checksum, and record each program with its version and source.

## Workplace note

In most companies staff cannot install software at all; IT installs from an approved list, sometimes called an allow list, and keeps a software inventory. This is not distrust: it is one of the most effective controls against malware and licence fines. If you need a tool, request it with the reason and the official source.
