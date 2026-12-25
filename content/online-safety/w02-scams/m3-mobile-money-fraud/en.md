---
id: m3-mobile-money-fraud
lang: en
title: "Mobile money and fake-agent fraud"
minutes: 90
outcomes:
  - "Recognise mobile money scams: wrong-transfer, fake agent, fake customer care, SIM swap."
  - "Protect a mobile money wallet: PIN, limits, SIM PIN and transaction checks."
  - "Report fraud quickly to the provider through official channels."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** A driver lost a month's wages

A driver received an SMS saying "Le 1,000 sent to you by mistake, please send it back". He checked his balance quickly, saw a number, and sent 1,000 back. There had been no real transfer: the SMS was fake. Another driver gave his PIN to a "customer care agent" who called him. Mobile money is how most of our drivers are paid. This matters more than anything else in the drive.

## Concept

Mobile money is safe when its few rules are followed. Fraud almost always works by persuading **you** to send money or reveal your **PIN**.

**Common frauds**

- **Wrong transfer.** A fake SMS that looks like a provider message says money arrived by mistake; then a call or message asks for it back. Check only in the official app or USSD menu, never by the SMS, and look for the provider's official sender name. If money really arrived by mistake, the provider reverses it, not you.
- **Fake customer care.** A caller says your wallet is blocked or you have won, and asks for your PIN or to "dial this code". Your provider never asks for your PIN. Some USSD codes they ask you to dial transfer money or change settings.
- **Fake agent.** Someone at a stall or on the phone offers a "better rate" or asks you to withdraw on their behalf. Use registered agents with visible branding; count cash before leaving.
- **SIM swap.** The criminal takes over your phone number (Week 1, Mission 3), then resets your wallet. Signs: your phone suddenly has no network for hours in a normal area. Call your operator immediately from another phone.

**Protect your wallet**

- A PIN nobody else knows: not your birthday, not shared with family, never told to "agents" or "customer care".
- Cover the keypad when entering it; clear your screen afterwards.
- Set a SIM PIN, and use the provider app's own lock (fingerprint or PIN) where available.
- Check every transaction message against the app or USSD balance.
- Keep the provider's **official customer care number** saved from the SIM pack or official website, not from a message.

**If it happens: report fast.** Call the provider's official number immediately with the transaction ID; quick reports give the best chance of freezing the receiving wallet. Then report to the police (many countries have a cybercrime unit) and keep screenshots.

**Visual:** the step-through "The wrong-transfer trick" shows the fake SMS, the real balance in the app (unchanged), and the moment the victim sends real money.

## Watch it done

Ibrahim walks the driver through checking a "wrong transfer":

1. He ignores the SMS and opens the provider's app (or dials the official USSD menu). The balance has not changed and there is no incoming transaction.
2. He looks at the SMS sender: an ordinary phone number, not the provider's official sender name.
3. He blocks the number and forwards the SMS to the operator's scam-reporting short code listed on the official website.
4. He saves the official customer care number in the driver's contacts as "MOBILE MONEY OFFICIAL".

## Lab

1. Using `OS/W02/mobile-money-cases.csv` (from the Lab Kit), read 8 short cases. For each, name the fraud type, the moment it could have been stopped, and the correct action.
2. Find your own mobile money provider's official customer care number and scam reporting channel on its official website or SIM pack. Record where you found them.
3. Review your own wallet: PIN only you know, app lock on, SIM PIN on. Record only yes or no for each.
4. Write a one-page "Mobile money safety" poster in plain language for the drivers' rest room, with five rules and the official reporting step.
5. Run `lil-check os-w02-m3`.

## Your variation

A driver's phone has had "no service" for three hours, while other phones next to it work fine. What do you think is happening, and what should he do in the next ten minutes?

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: name the fraud in each mobile-money scenario, harden your own wallet (PIN, SIM PIN, app lock, saved official number), and write the fast-report steps if money leaves wrongly.

## Workplace note

Businesses paying staff or suppliers by mobile money should require two people to approve large or new-recipient payments and confirm changes to payee numbers by phone. Mobile money providers and regulators publish fraud guidance; use the official version for your country when you teach others.
