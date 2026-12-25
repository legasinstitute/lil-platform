---
id: m1-anatomy-of-a-phishing-email
lang: en
title: "Anatomy of a phishing email"
minutes: 120
outcomes:
  - "Find the warning signs in an email: sender, links, urgency, requests, attachments."
  - "Check a link's real destination before clicking."
  - "Report phishing the right way without forwarding it to colleagues."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** "Your mailbox is full"

This morning eight people got an email saying "Your KFL mailbox is full, click here to keep your messages". Two clicked and typed their password. We need everyone to be able to spot these in seconds. Learn the signs, then help me build the training pack.

## Concept

**Phishing** is a message that pretends to be someone you trust in order to make you click, type a password, open a file or send money. Most cyber attacks on organisations begin with one.

**Six warning signs**

1. **Sender address.** The display name says "KFL IT Support", but the address is `it-support@kfl-mail.example` or `kfl.helpdesk@gmail.com`. Look at the address itself, not the name.
2. **Urgency or fear.** "Within 24 hours", "account suspended", "final notice". Pressure is designed to stop you thinking.
3. **A link whose real destination does not match.** Hover over it (on a phone, press and hold) and read the address that appears. The part just before `.com`, `.org`, `.sl` and so on is the real site: `kfl.example.login-secure.net` belongs to `login-secure.net`, not KFL.
4. **A request for credentials, payment or secrecy.** Real IT teams do not ask for your password by email. Real managers do not ask you to buy gift cards secretly.
5. **Unexpected attachments**, especially `.zip`, `.html`, `.iso`, macro documents (`.docm`, `.xlsm`), or "invoice" files from someone you do not deal with.
6. **Generic greeting and small mistakes.** "Dear user", odd spelling, a logo slightly wrong. Modern phishing can be perfectly written, so this sign is the least reliable.

**One sign is enough to stop and check.** Verify through a channel you already trust: type the website address yourself, or call the person on a number you already have. (Crucially, do **not** reply to the message or call the number *it* gives — attackers put their own number there. This is why security agencies name "verify independently" as the core defence, and why phishing and other social engineering remain the **number-one way attackers first get in**.)

**Report, do not forward.** Use the **Report phishing** button if your email has one, or send it as an attachment to IT if that is your organisation's process. Forwarding it to colleagues "as a warning" spreads the dangerous link.

**Visual:** the H5P hotspot exercise "Find the six signs" shows a convincing fake KFL email; click each warning sign to reveal why it matters.

## Watch it done

Ibrahim opens the "mailbox full" email:

1. The display name is "KFL Mail Admin" but the address is `mail-admin@kfl-office365.example`. KFL's real domain is `kfl.example`.
2. Hovering over "KEEP MY MESSAGES" shows `https://kfl.example.mailbox-verify.example/login`, whose real site is `mailbox-verify.example`.
3. "Within 12 hours" and "all messages will be deleted": urgency.
4. He clicks **Report phishing** in the mail app, then posts a short warning in the staff channel describing the subject line, without the link.

## Lab

Run `lil-check seed os-w02`. It creates `OS/W02/emails/` with 10 practice emails (.eml, invented, links point to harmless `.example` addresses) and a sorting sheet `email-sort.csv`.

1. Open each email in a mail app or text editor. Do not click links; read them.
2. In `email-sort.csv`, mark each email `phishing` or `legitimate`, list the warning signs you found by number (1–6), and write the real domain of any link.
3. For one phishing email, write the warning you would post to staff: subject line, what it asks for, what to do. No link.
4. Run `lil-check os-w02-m1`.

## Your variation

An email appears to come from the CEO's real address: "I'm in a meeting, I need you to pay this supplier urgently, don't call me, just do it." The address is genuine. Write what you do and why.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: find all the warning signs in a set of real-looking emails, read each link's true destination, and build the team's 'spot it in seconds' card — reporting, not forwarding.

## Workplace note

Many organisations run simulated phishing exercises; reporting quickly matters more than never clicking. If you clicked, report immediately (Mission 4): early reports let IT block the attack for everyone. Real messages from a genuine but compromised account are the hardest phishing of all, which is why payment requests are always verified by phone.
