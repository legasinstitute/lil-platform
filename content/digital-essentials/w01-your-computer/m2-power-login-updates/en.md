---
id: m2-power-login-updates
lang: en
title: "Turning on, logging in, staying updated"
minutes: 150
outcomes:
  - "Choose correctly between sleep, restart and shut down."
  - "Sign in, lock the screen and sign out safely."
  - "Check for and install operating system updates."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mariama Kamara
**Subject:** Laptops left open at lunch

Yesterday two laptops were left unlocked on desks at lunchtime, and one has not been updated since last year. From today, every laptop must be locked when its owner walks away, and updates must be installed every week. Please learn the routine, then write me a short "power and updates" note I can give every new starter.

## Concept

**Sleep, restart and shut down** each have a job.

- **Sleep** pauses everything and uses a little battery. Open the lid and your work is still there. Use it for short breaks.
- **Restart** closes everything and starts fresh. It finishes installing updates and fixes many small problems, such as a frozen program or Wi-Fi that will not connect.
- **Shut down** switches off completely. Use it at the end of the day, before travelling, or before opening the device.

**Your account** is your identity on the computer. It keeps your files, settings and passwords separate from other people's. Never share it, and never use someone else's.

**Locking** hides your screen behind your password while keeping everything open. Lock every time you step away, even for a minute: on Windows press **Windows + L**; on Ubuntu press **Super + L** (the Super key is the Windows key).

**Signing out** closes your programs and leaves the computer ready for another person. Use it on shared computers.

**Updates** repair security holes that attackers already know about. An unpatched computer is like a door with a broken lock that everyone knows about. Most attacks on offices succeed through software that was never updated, so updating is one of the most effective security habits there is.

**Visual:** the step-through "What happens when you press the power button" shows the computer checking its parts, loading the operating system from storage into memory, and finally asking who you are.

## Watch it done

Mariama runs her weekly routine on Windows 11:

1. **Settings > Windows Update > Check for updates.** She installs everything offered, then chooses **Restart now** before lunch so it does not interrupt work.
2. After the restart she signs in and opens **Windows Update** again: it says **You're up to date**.
3. She stands up to leave and presses **Windows + L**. The lock screen appears.

On Ubuntu, she opens **Software Updater**, installs the updates it lists, and restarts if asked. In a terminal the same thing is `sudo apt update` and then `sudo apt upgrade`.

## Lab

1. Check for updates on your computer and install them. If they need a restart, restart.
2. Write down the date and what was installed. On Windows, see **Update history**; on Ubuntu, the Software Updater lists names before installing.
3. Practise locking: lock with the keyboard shortcut and unlock with your password five times, until you do it without thinking.
4. Set your screen to lock automatically after 5 minutes of no activity. On Windows, open **Settings > Accounts > Sign-in options** and set when Windows should require sign-in again; also check **Settings > System > Power** for the screen timeout. On Ubuntu, use **Settings > Privacy > Screen Lock** (in some versions, **Settings > Privacy & Security > Screen Lock**).
5. Write Mariama's note: at most 8 short lines, covering lock, sleep, restart, shut down and weekly updates. Save it in `Documents/LIL`.

## Your variation

Ibrahim, a driver, says his laptop "has never needed updates in two years and works fine". Write him a reply of three or four sentences that explains, without technical words, why he should update now.

## Check

Answer the questions in this Mission's check.

## Workplace note

Many companies force updates and automatic locking through central settings, so staff cannot switch them off. A common mistake is clicking "Remind me later" on an update for weeks: the longer you wait, the bigger and slower the update becomes, and the longer the door stays open.
