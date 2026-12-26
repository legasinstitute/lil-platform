---
id: m4-if-you-clicked
lang: en
title: "What to do if you clicked"
minutes: 90
outcomes:
  - "Act in the right order in the first 30 minutes after clicking, typing a password or sending money."
  - "Change passwords, end sessions and check account recovery settings after a compromise."
  - "Report without shame so others are protected."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** People hide it when they click

The two people who typed their password into the "mailbox full" page told nobody for two days, because they were embarrassed. In those two days the attacker read their email and sent phishing to our customers from their accounts. Speed matters more than blame. Please write our "I clicked" card.

## Concept

Anyone can be fooled, including security professionals. What matters is what happens next. **Report immediately**: every minute counts, and reporting is the professional thing to do.

**The first 30 minutes: what to do depends on what you gave away**

| What happened | Do now |
|---|---|
| Typed a password into a fake page | From a safe device, change that password, and the same password anywhere you reused it. Sign out of all sessions. Check MFA and recovery email/phone have not been changed. Report. |
| Opened an attachment or installed something | Disconnect from the network (Wi-Fi off, cable out). Do not keep using the device for sensitive work. Report to IT; do not try to "clean" it yourself at work. |
| Shared an MFA code or approved a prompt | Change the password, sign out all sessions, review sign-in activity, report. |
| Sent money or a PIN | Call the bank or mobile money provider's official number now with the transaction details; then report to the police and your organisation. |
| Just clicked a link, typed nothing | Close the page, report. Usually no further harm, but IT may want to check. |

**After the first 30 minutes**

- Check the account's **recovery options**, **forwarding rules** and **connected apps**: attackers add these to get back in. In email, look for new filters that forward or delete messages.
- Review recent **sent messages** and warn contacts who may have received scams from you.
- Keep evidence: screenshots, the message, times. Do not delete the phishing email before IT has seen it.

**Interactive:** I clicked: now what?. Fatmata typed her password into a fake page at 09:12. The next thirty minutes decide how bad it gets.

## Watch it done

Ibrahim helps Fatmata, who typed her password into the fake page:

1. From her laptop (not the one she was using when she clicked, in case it was infected), he changes her email password and turns on MFA with an authenticator app.
2. **Security > Sign out of all other sessions**. He checks recovery phone and email: unchanged.
3. In email settings, he finds a new rule that forwarded every message to an outside address. He deletes it and screenshots it for IT.
4. He checks Sent items: 40 phishing emails to customers. Mariama sends customers a short warning from a different account.
5. He reports the incident with times and screenshots.

## Lab

1. Use the decision tree to work through the six scenarios in `OS/W02/clicked-scenarios.csv` (Lab Kit). For each, write the first three actions in order.
2. On your own email account, find and record where these settings are (not their values): active sessions / sign out everywhere, recovery email and phone, forwarding rules or filters, connected apps.
3. Using `OS/W02/clicked-card-template.md`, write KFL's one-page "I clicked" card: no blame, one reporting contact, and the steps for each situation.
4. Run `lil-check os-w02-m4`.

## Your variation

A colleague whispers that she sent her bank details to a fake "HR" form yesterday and asks you not to tell anyone. Write what you say to her.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: for each incident type, write the correct first-30-minutes steps in order, then run the recovery checks (sessions, recovery options, forwarding rules) on one of your own accounts.

## Workplace note

Good organisations have a no-blame reporting culture for security mistakes, because hidden incidents cause the most damage. Many data protection laws require organisations to report serious personal data breaches to a regulator within a short deadline (72 hours under the GDPR), which is only possible if staff report quickly.
