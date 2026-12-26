---
id: m1-passwords-and-mfa
lang: en
title: "Passwords and MFA"
minutes: 150
outcomes:
  - "Apply a modern password policy."
  - "Rank MFA methods by strength."
  - "Reset passwords safely after verifying identity."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Help Kofi choose a password

Kofi's account needs a new password. He suggested ten options (`candidate-passwords.csv`). Check them against our policy and the breached list, and rank the MFA methods we can offer staff.

## Concept

**KFL password policy** (in line with current guidance such as NIST SP 800-63B):
- At least **12 characters**; long passphrases ("green mango lorry sings") are encouraged; spaces allowed.
- Not on a **breached or common password list**.
- Must not contain the **username, the person's name** or the **company name** ("kfl").
- No forced regular changes; change only if compromise is suspected.
- A password manager is recommended.

**Multi-factor authentication (MFA)** adds something you have or are. From strongest to weakest:
1. `passkey_or_security_key`: phishing-resistant; works only on the real site.
2. `authenticator_app` (codes or push with number matching).
3. `sms_code`: can be stolen by SIM swap or phishing.
4. `email_code`: depends on the email account's own security.

**Password resets**: verify identity before resetting (call back on the number in HR records, or a manager's confirmation); never reset based on an email or a caller alone. Give a temporary password through a separate channel and require a change at next sign-in. Never ask for or write down a user's current password.

**Interactive:** MFA strength. Five ways to sign in and three kinds of attack. See which one still stands at the end.

## Watch it done

Ama checks P4, "Kofi.Boateng#2027": 17 characters, but it contains his name: reject. P2, "green mango lorry sings": 23 characters, not breached, no name: accept.

## Lab

1. Run `lil-check seed its-m6`. Read `candidate-passwords.csv` and `breached-passwords.txt`.
2. Write `ITS/M6/password-decisions.csv` (`id,decision`): `accept` or `reject`.
3. Write `ITS/M6/mfa-ranking.txt`: the four methods from `mfa-methods.txt`, one per line, strongest first.
4. Run `lil-check its-m6-m1`.

## Your variation

Turn on the strongest MFA your own email account offers. Which method did you choose, and why?

## Check

Answer the questions in this Mission's check.

## Workplace note

Account takeover is the most common way attackers get in. Support staff who reset passwords carefully and push strong MFA stop it at the door.
