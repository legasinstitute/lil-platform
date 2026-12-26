---
id: m1-printers
lang: en
title: "Printers"
minutes: 150
outcomes:
  - "Explain how network printing works."
  - "Diagnose common printer faults."
  - "Fix print queues and drivers safely."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** The printer is broken (again)

Six printer tickets this week (`printer-tickets.csv`). Find the cause of each so we stop calling the vendor for things we can fix.

## Concept

**How office printing works**: PCs send jobs to a **queue** (on each PC or on a print server); the **spooler** service passes them to the printer over the network (by IP address or name) using a **driver** that speaks the printer's language.

**Common causes**
- `ip_changed`: printer got a new address from DHCP; PCs still send to the old one. Fix: give printers a **DHCP reservation** or fixed address, then update the port.
- `spooler_stuck`: jobs stuck on one PC. Fix: `net stop spooler`, clear `C:\Windows\System32\spool\PRINTERS`, `net start spooler` (Linux: restart CUPS).
- `driver`: garbage output after an update installed a generic driver. Fix: install the vendor's driver for that model.
- `toner_low`: faded pages, streaks. Fix: replace toner; check the status page.
- `wrong_default_printer`: job went elsewhere. Fix: set the right default; turn off "let Windows manage my default printer".
- `paper_jam`: follow the printer's door-by-door instructions; never pull paper backwards against the rollers.

First questions: one user or everyone? one printer or all? since when, and what changed?

**Interactive:** A print job's journey. Efua presses Print and nothing comes. Follow the job and see where it can get stuck.

## Watch it done

Ama takes PR1: every PC shows Offline since the router was replaced, and the printer now has 10.20.0.187 instead of .30: ip_changed. She reserves .30 for the printer on the new router and restarts it.

## Lab

1. Run `lil-check seed its-m7` and read `printer-tickets.csv`.
2. Write `ITS/M7/printer-diagnosis.csv` (`id,cause`): `ip_changed`, `spooler_stuck`, `driver`, `toner_low`, `wrong_default_printer`, `paper_jam`.
3. Run `lil-check its-m7-m1`.

## Your variation

Print a configuration or status page from any printer you can use (or find how in its manual). Which IP address and driver does it use?

## Check

Answer the questions in this Mission's check.

## Workplace note

Printers produce a large share of desk tickets. Fixing the common causes yourself saves vendor fees and users' time.
