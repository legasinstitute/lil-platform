---
id: m3-software-the-admin-way
lang: en
title: "Installing and updating software the admin way"
minutes: 120
outcomes:
  - "Install, update and remove software with apt and winget from the command line."
  - "Find which package provides a file and which version is installed."
  - "Plan updates safely: test, schedule, record, roll back."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Twelve laptops, one afternoon

We have 12 new laptops for the Makeni office and one afternoon to prepare them. Clicking through installers on each would take all week. Learn to install and update from the command line, and write the install list as a script so it can run on every machine the same way.

## Concept

**Package managers** install software from trusted repositories, check signatures and hashes, resolve dependencies, and update everything together.

**Linux (apt)**

```bash
sudo apt update                 # refresh the list of available versions
apt list --upgradable           # what would change
sudo apt upgrade                # install updates
sudo apt install htop curl git  # install
apt show git                    # details and version
dpkg -S /usr/bin/curl           # which package owns this file
sudo apt remove --purge PACKAGE # remove with configuration
```

**Windows (winget)**

```powershell
winget search 7zip
winget install --id 7zip.7zip -e
winget upgrade                  # list available updates
winget upgrade --all
winget list
winget export -o apps.json      # save the list; winget import -i apps.json on another machine
```

**Update discipline (change management light)**

1. **Know what will change** (`apt list --upgradable`, `winget upgrade`).
2. **Test first** on one machine or a test server.
3. **Schedule** updates outside working hours for servers; reboot if the kernel or core libraries changed (`/var/run/reboot-required` exists on Ubuntu).
4. **Record** what changed and when.
5. **Have a way back**: snapshot a virtual machine before major updates; know how to reinstall a previous version.

**Unattended updates** (`unattended-upgrades` on Ubuntu, Windows Update for Business) apply security fixes automatically; most organisations turn them on for security updates at least.

**Visual:** the step-through "What apt does" follows `apt install curl`: index lookup, dependency resolution, download, signature and hash check, unpack, configure.

## Watch it done

Kwame writes `makeni-setup.ps1`:

```powershell
$apps = "7zip.7zip", "Mozilla.Firefox", "TheDocumentFoundation.LibreOffice", "KeePassXCTeam.KeePassXC", "VideoLAN.VLC"
foreach ($a in $apps) { winget install --id $a -e --silent --accept-package-agreements }
winget upgrade --all --silent
```

He tests it on one laptop, then runs it on the other 11, and records versions with `winget list > installed.txt`.

## Lab

1. In Linux: update the package list, show what is upgradable, upgrade, and install `htop`, `curl`, `tree` and `git`. Record the commands and versions in `CC/W02/software-log.md`.
2. Use `dpkg -S` to find which packages own `/usr/bin/curl` and `/bin/ls`.
3. On Windows (or a classmate's, or in a written plan if you have no Windows): write `CC/W02/setup.ps1` that installs five apps with winget and updates all. If you can run it, add the output.
4. Write a five-step update plan for KFL's Ubuntu web server in `CC/W02/update-plan.md`.
5. Run `lil-check cc-w02-m3`.

## Your variation

Kwame asks: "The courier integration broke after last night's automatic updates. What should our update process have included?" Answer in four bullet points.

## Check

Answer the questions in this Mission's check.

## Workplace note

In organisations, software is installed through managed tools (Intune, Configuration Manager, Ansible, image builds) from an approved list, and updates follow a change process with testing and a rollback plan. Scripted, repeatable installs are the first step to that.
