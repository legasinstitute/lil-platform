---
id: m1-windows-and-linux
lang: en
title: "Windows and Linux compared, and your Linux lab"
minutes: 150
outcomes:
  - "Explain what an operating system does and how Windows and Linux differ."
  - "Set up an Ubuntu environment: WSL, VirtualBox or the browser fallback."
  - "Map common tasks between Windows and Linux."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Our servers run Linux

All KFL desktops run Windows, but the website, the courier integration and the backup server run Ubuntu Linux. You need both. Set up a Linux environment you can practise in safely, and make yourself a Windows-to-Linux cheat sheet.

## Concept

An **operating system (OS)** manages the hardware and gives programs a safe, shared way to use it: it schedules processes (Week 1), manages memory, organises files, controls who can do what (users and permissions), talks to devices through **drivers**, and provides the network stack. The core part is the **kernel**.

| | Windows | Linux (Ubuntu) |
|---|---|---|
| Typical use | Desktops, Active Directory, many business apps | Servers, cloud, containers, network devices, Android's kernel |
| Licence | Proprietary | Open source (GPL kernel); free to use |
| File system layout | Drive letters: `C:\Users\name` | One tree from `/`: `/home/name`, `/etc`, `/var/log` |
| Path separator | `\` | `/` |
| Case-sensitive names | No (mostly) | Yes: `Report.txt` and `report.txt` are different |
| Admin account | Administrator, UAC prompts | root, `sudo` |
| Software | Installers, Microsoft Store, `winget` | Packages: `apt`, snap |
| Shell | PowerShell, cmd | bash |
| Configuration | Settings, Registry, Group Policy | Text files in `/etc` |
| Logs | Event Viewer | `/var/log`, `journalctl` |

**Your Linux lab: three options**

1. **WSL (Windows Subsystem for Linux)**, recommended on Windows 10/11: in an administrator PowerShell run `wsl --install`, restart, create a Linux username and password. You get a real Ubuntu shell beside Windows.
2. **VirtualBox** (free): a whole Ubuntu virtual machine. Needs about 4 GB RAM to spare and virtualisation enabled in the firmware.
3. **Browser fallback**: a small Linux system that runs inside the browser (v86), provided on your course page, for machines that cannot run 1 or 2. Slower, but enough for Weeks 2–3.

**Interactive:** Same task, two systems. Windows and Linux solve the same problems with different words. Match them one task at a time.

## Watch it done

Kwame installs WSL on a Windows 11 laptop: `wsl --install` in an administrator terminal, restart, Ubuntu opens and asks for a username. In the Ubuntu shell:

```bash
cat /etc/os-release
uname -r
sudo apt update && sudo apt upgrade -y
```

He opens the Linux home folder from Windows by typing `\\wsl$` in File Explorer, and notes the two worlds share files but have separate users.

## Lab

1. Set up one Linux option (WSL, VirtualBox or browser fallback). Record which and why in `CC/W02/linux-lab.md`.
2. In Linux, run `cat /etc/os-release`, `uname -r`, `whoami`, `pwd`, `ls /`, and save the output in the same file.
3. Build a 20-row Windows-to-Linux cheat sheet `CC/W02/cheatsheet.md` (task, Windows, Linux), all tried yourself.
4. Run `lil-check cc-w02-m1` (inside Linux if you can: `lil-check` works on Ubuntu too).

## Your variation

The Kenema office wants to "switch everything to Linux to save licence money". Write a balanced five-line note for Kwame: benefits, risks, and what you would check first.

## Check

Answer the questions in this Mission's check.

## Workplace note

Most organisations run both: Windows for staff desktops and identity (Active Directory or Entra ID), Linux for servers and cloud. Job adverts for support, cloud, network and security roles almost always ask for both.
