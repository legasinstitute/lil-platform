---
id: m2-power-login-updates
lang: en
title: "Turning on, logging in, staying updated"
minutes: 150
outcomes:
  - "Choose correctly between sleep, hibernate, restart and shut down — and know why Restart, not Shut down, finishes an update."
  - "Sign in, lock the screen and sign out safely, and set the machine to lock itself."
  - "Check for and install operating-system updates on Windows and Linux, and explain why patching is the single highest-value security habit."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mariama Kamara
**Subject:** Laptops left open at lunch, and one never updated

Yesterday two laptops were left unlocked on desks at lunchtime, and one has not had an update since last year. From today every laptop must lock when its owner steps away, and updates must be installed every week. Learn the routine, then write me a short "power and updates" note I can hand every new starter.

## Concept

**Sleep, hibernate, restart and shut down each have a job.**

- **Sleep** pauses everything in memory and uses a little battery; lift the lid and your work is there. For short breaks.
- **Hibernate** writes your open session to storage and powers off completely — no battery drain, slower to resume. For long breaks or a dying battery; Windows can hibernate automatically before the battery runs out so unsaved work survives.
- **Restart** closes everything and boots fresh. It is the fix for a frozen program, Wi-Fi that will not connect, and — importantly — it is what finishes installing updates.
- **Shut down** switches off at the end of the day, before travel, or before opening the case.

**One catch worth knowing — Fast Startup.** On Windows (since Windows 8, on by default) "Shut down" is not a true full shutdown: it saves the system kernel and drivers to disk, like a partial hibernate, so the next boot is faster. The trade-off is that a normal shutdown does **not** clear memory or finish every pending update. **Restart always does a full, clean boot** — which is exactly why "Restart" is the reliable way to apply updates and to clear a machine that is misbehaving. Rule of thumb: when something is wrong, or an update is pending, choose **Restart**, not Shut down.

**Your account** is your identity on the machine — it keeps your files, settings and saved passwords separate from everyone else's. Never share it; never use someone else's.

**Locking** hides the screen behind your password while leaving everything running. Lock every time you walk away, even for a minute: **Windows + L** on Windows, **Super + L** on Ubuntu. **Signing out** closes your programs and hands the machine to the next person — use it on shared computers.

**Updates repair security holes that attackers already know about.** This is not housekeeping; it is the single most effective security habit there is — see the next section for why.

**Visual:** the step-through "What happens when you press the power button" shows the machine checking its parts, loading the OS from storage into memory, then asking who you are.

## Why updates matter — the part most people skip

When a vendor fixes a flaw, it publishes a **patch** and a public **CVE** record describing the flaw. Attackers read those too: they reverse-engineer the fix to build an exploit, then scan the internet for machines that have not applied it yet. So the day a patch ships is the day the race starts — and unpatched machines lose it.

This is not a small risk. Across the industry, exploiting a software vulnerability has become the **most common way a breach begins**, and roughly **six in ten breaches** trace back to a vulnerability for which a fix already existed. The most damaging outbreaks in history — WannaCry, NotPetya — spread through a hole that had **already been patched** weeks earlier; the victims simply had not applied it. An unpatched computer is a door with a lock everyone knows is broken.

**How the pros keep up.** Microsoft ships most fixes on **"Patch Tuesday," the second Tuesday of each month**, with emergency "out-of-band" patches for anything urgent. Large organisations do not trust each person to click "update" — they run **patch management**: a tool inventories every device, tests patches, pushes them on a schedule, retries machines that were offline, and reports which devices are still exposed. You are the human half of that on your own machine. The habit is weekly, and prompt.

## Watch it done

**Windows 11**
1. **Settings → Windows Update → Check for updates.** Install everything offered.
2. Choose **Restart now** (before lunch, not mid-task) — Restart, not Shut down, so the update actually completes and memory is cleared.
3. After the reboot, open **Windows Update** again; it reads **You're up to date**. Check **Update history** for what went in.

**Ubuntu Linux**
- Graphical: open **Software Updater**, install what it lists, restart if asked.
- Terminal, the exact same thing IT would run: `sudo apt update` (refresh the list of available updates) then `sudo apt upgrade` (install them). `apt list --upgradable` shows what is pending.
- Ubuntu installs **security** updates automatically by default through **unattended-upgrades** (runs daily) — but feature and kernel updates, and the reboot, still need you. Long-term-support (**LTS**) releases get five years of free security fixes; **Ubuntu Pro** (free for personal use on a few machines) extends that and adds **Livepatch**, which applies kernel security fixes without a reboot.

## Lab

1. Check for and install updates on your machine. If a restart is needed, **Restart** (not Shut down). Record the date and what was installed (Windows: Update history; Ubuntu: Software Updater list or `apt list --upgradable` before upgrading).
2. Practise locking: lock with the keyboard shortcut and unlock five times, until it is automatic.
3. Make the machine lock itself after **5 minutes** idle. Windows: **Settings → Accounts → Sign-in options** (require sign-in on wake) plus **Settings → System → Power** (screen timeout). Ubuntu: **Settings → Privacy → Screen Lock**.
4. Write Mariama's new-starter note: at most 8 short lines covering lock, sleep, restart-to-update, shut down, and weekly updates. Save it in `Documents/LIL`.

## Your variation

Ibrahim, a driver, says his laptop "has never needed updates in two years and works fine." Write him three or four sentences, no jargon, that explain why "works fine" and "safe" are not the same thing, and why he should update this week.

## Check

Answer this Mission's check questions.

## Task

Complete the graded task: patch your machine, set it to auto-lock, and deliver the new-starter note — with evidence that you actually did it.

## Workplace note

Most companies do not leave this to goodwill: they **force** updates and automatic screen-locking through central management (an MDM/UEM tool or Group Policy) so nobody can switch them off, and they track a patch deadline — critical fixes within days, not "Remind me later" for weeks. The longer you defer, the larger and slower the eventual update, and the longer the door stays open. Clicking "Remind me later" on security updates is, in audit terms, an accepted risk somebody will eventually have to answer for.
