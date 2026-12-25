---
id: m4-public-wifi-and-hotspots
lang: en
title: "Public Wi-Fi and hotspots"
minutes: 75
outcomes:
  - "Explain what HTTPS protects on public Wi-Fi and what it does not."
  - "Recognise fake hotspots and risky network settings."
  - "Set up a phone hotspot securely and choose safer connections for sensitive tasks."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** Hotel Wi-Fi in Kenema

Drivers on overnight runs use hotel and café Wi-Fi to send delivery photos and check mobile money. One hotel had two networks, "Hotel_Guest" and "Hotel Guest Free". And Abu's phone hotspot is called "Abu's iPhone" with the password `12345678`, shared with the whole depot. What are the real risks, and what should the rules be?

## Concept

**What HTTPS does.** Most websites and apps now encrypt traffic (HTTPS, the padlock). On public Wi-Fi, people on the same network cannot read what you send to an HTTPS site. That removes much of the old risk.

**What is still risky**

- **Fake hotspots ("evil twins")**: a network named like the real one, run by an attacker, may show fake login pages ("sign in with your email to use Wi-Fi") to collect passwords, or push fake updates.
- **Captive portal tricks**: hotel or café login pages asking for more than they need (your email password, card number).
- **Unencrypted sites and old apps** still leak what you send.
- **Sharing settings**: your laptop may share files or printers on "Public" networks if set to "Private".

**Safer habits**

- Ask staff for the exact network name. If unsure, use your **phone's mobile data** or your own hotspot for banking, mobile money and work logins.
- On Windows, connect as **Public network** (**Settings > Network & internet > Wi-Fi > [network] > Public network**).
- Never install anything a Wi-Fi login page offers.
- Turn off **auto-join** for public networks you do not use regularly.
- Use your organisation's **VPN** if it provides one. A VPN hides your traffic from the local network; it does not make a dangerous website safe.

**Your own hotspot**

- **WPA2 or WPA3** security (never "Open").
- A strong password (a passphrase), changed after sharing it widely.
- A name that does not identify you or your phone model.
- Turn the hotspot off when not in use.

**Visual:** the step-through "Two networks, one name" shows a traveller joining an evil twin, a fake login page, and what HTTPS and a careful habit each prevent.

## Watch it done

Ibrahim fixes Abu's hotspot: renames it from "Abu's iPhone" to "KFL-Truck-4", sets WPA2/WPA3 with a new passphrase, turns "Maximise compatibility" off only if all devices still connect, and shows Abu how to turn the hotspot off from the control panel. In the hotel, he asks reception for the network name, joins "Hotel_Guest", sets it to Public on the laptop, and uses mobile data on his phone for mobile money.

## Lab

1. Write the "Wi-Fi on the road" rules for KFL drivers: at most six lines, in `OS/W03/wifi-rules.md`.
2. Check your own phone hotspot settings: name, security type, password strength. Record only type and whether you changed them.
3. On your laptop, find where to set a network as Public or Private and record the path. Set your home network to Private and any public network to Public.
4. Run `lil-check os-w03-m4`.

## Your variation

A café's Wi-Fi login page asks for your email address and email password "to verify you". What is happening and what do you do?

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: set up your phone hotspot securely, decide for a list of tasks whether public Wi-Fi is acceptable or you'd switch to mobile data, and explain what HTTPS does and does not protect.

## Workplace note

Many companies require staff to use a company VPN or a zero-trust access service on any network outside the office, and block access to internal systems otherwise. Report suspicious networks near the office (for example a network copying the office Wi-Fi name): it may be an attempt to catch staff passwords.
