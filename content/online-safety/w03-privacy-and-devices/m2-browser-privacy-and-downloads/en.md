---
id: m2-browser-privacy-and-downloads
lang: en
title: "Browser privacy and safe downloads"
minutes: 90
outcomes:
  - "Configure a browser for privacy and safety: updates, HTTPS-only, tracking protection, extensions."
  - "Recognise fake download buttons, fake update pop-ups and scareware."
  - "Manage what the browser remembers: cookies, history, saved passwords."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** "Your PC is infected, call this number"

The front-desk computer showed a full-screen red warning: "Your computer is infected! Call Microsoft now", with loud alarms. Mariama almost called. The same week someone downloaded a "free PDF converter" that installed three toolbars. Please lock down the office browsers and teach us what to ignore.

## Concept

**The browser is the front door.** Most of your online life passes through it, so its settings matter.

**Set up once**

- **Updates** automatic (Chrome, Edge and Firefox update themselves; restart the browser when asked).
- **HTTPS-only / Always use secure connections** on (Digital Essentials Week 6).
- **Tracking protection**: Firefox Enhanced Tracking Protection (Standard or Strict); in Chrome and Edge, block third-party cookies and use the tracking prevention setting.
- **Safe Browsing** (Chrome, Edge) or **Block dangerous and deceptive content** (Firefox) on: warns about known malicious sites and downloads.
- **Extensions**: keep only ones you use, from the official store, from known publishers. Extensions can read everything on every page.
- **Notifications**: block sites from sending notifications unless you need them; scam sites use notification spam.

**What to ignore**

- **Scareware**: full-screen warnings, alarms, "call Microsoft" numbers. Real Windows and antivirus warnings never give a phone number to call. Close the tab (**Ctrl + W**), or close the browser (**Alt + F4**, or Task Manager if needed).
- **Fake download buttons**: big green "DOWNLOAD" adverts on download sites. Get software from the publisher or the official store (Digital Essentials Week 6).
- **Fake update pop-ups**: "Your browser is out of date, install this update". Browsers update themselves; never install updates from a web page.

**Private browsing** stops the browser saving history and cookies on *your* device. It does not hide you from websites, your employer or your internet provider. Use it on shared computers.

**Clearing data**: on shared computers, sign out of everything and clear cookies and history at the end. **Ctrl + Shift + Delete** opens the clear-data dialog in most browsers.

**Visual:** the H5P hotspot "Real or scareware?" shows four browser warnings, two genuine and two fake; find the signs that tell them apart.

## Watch it done

On the front-desk PC (Firefox):

1. **Settings > Privacy & Security**: Enhanced Tracking Protection set to Strict; HTTPS-Only Mode in all windows; Block dangerous and deceptive content ticked.
2. **Add-ons and themes**: removes the three toolbars and an unknown "PDF helper"; keeps the password manager extension.
3. **Settings > Privacy & Security > Permissions > Notifications**: removes 14 sites; ticks "Block new requests".
4. Uninstalls the "free PDF converter" from Windows settings, and runs a Microsoft Defender full scan.
5. Shows Mariama how to close a scareware page with **Alt + F4**.

## Lab

1. Harden your main browser: updates, HTTPS-only, tracking protection, safe browsing, notification blocking. Record each setting's location and state in `OS/W03/browser-record.yaml`.
2. List all extensions; remove any you do not use or recognise. Record names removed.
3. Open the practice page `OS/W03/scareware-demo.html` from the Lab Kit (offline, harmless). Note three signs that it is fake, then close it with the keyboard.
4. Clear cookies and history for one site you no longer use, using the clear-data dialog.
5. Run `lil-check os-w03-m2`.

## Your variation

A colleague uses a free VPN extension "so nobody can see what I do". Write two sentences on what it does and does not protect, and the risk of free VPN extensions.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: harden a browser (updates, HTTPS-only, tracking protection, extensions, notifications), then correctly judge a set of warnings as real or scareware and show the safe way to close a fake one.

## Workplace note

Companies usually manage browser settings and allowed extensions centrally. Report any scareware page or unexpected extension to IT rather than calling any number shown. Tech-support scams that persuade people to install remote-access tools are a common way criminals take control of business computers.
