---
id: m3-mfa-everywhere
lang: en
title: "Multi-factor authentication everywhere"
minutes: 120
outcomes:
  - "Explain why a second factor stops most account takeovers."
  - "Turn on an authenticator app or passkey for email, social media and banking."
  - "Store recovery codes safely and avoid SMS where better options exist."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** The Facebook page takeover

When the KFL Facebook page was taken over, the attacker had the password, but if we had had a second factor turned on, the password alone would not have been enough. This week, please turn on multi-factor authentication for your own key accounts and write the one-page guide we will give every member of staff.

## Concept

**Multi-factor authentication (MFA)**, also called two-step verification, means proving who you are with two different kinds of thing:

- something you **know** (password, PIN);
- something you **have** (your phone with an authenticator app, a security key);
- something you **are** (fingerprint, face) to unlock a device or passkey.

A stolen password alone is then not enough. This is the single highest-value thing you can do: Microsoft, which sees hundreds of millions of identity attacks a day, has reported that **over 99.9% of the accounts that get compromised did not have MFA on**, and that turning it on blocks the vast majority of automated attacks. The strongest form — **passkeys** — goes further. A passkey (built on the FIDO2 / WebAuthn standard behind Apple, Google and Microsoft sign-in) is a cryptographic key pair: the secret half never leaves your device and is never typed, so there is nothing to phish, reuse or leak. Passwords are blamed for the majority of breaches; passkeys remove the password entirely. Where a service offers a passkey, that is the one to use.

**Options, from weakest to strongest**

1. **SMS codes.** Better than nothing, but vulnerable to **SIM swap** (an attacker persuades or bribes someone at the mobile operator to move your number to their SIM) and to phishing.
2. **Authenticator app codes** (TOTP): Aegis, 2FAS or Google Authenticator on Android; 2FAS or Google Authenticator on iPhone, or the TOTP feature in KeePassXC and Bitwarden. Codes change every 30 seconds and never travel by SMS.
3. **Push approval** ("Is this you trying to sign in?"). Convenient, but attackers send repeated prompts hoping you tap Approve: never approve a sign-in you did not start.
4. **Passkeys and security keys.** No code to type, and they only work on the real website, so they cannot be phished. Where a service offers passkeys, use them.

**Recovery codes.** When you turn on MFA, most services give you one-time **recovery codes** in case you lose your phone. Print or write them, and store them with the same care as your master passphrase. Without them, losing your phone can mean losing the account.

**Your phone number is also an account.** Ask your mobile operator to add a SIM PIN or port-out protection where available, and set a SIM PIN on the phone itself.

**Visual:** the step-through "Password stolen: with and without MFA" shows the same phishing attack succeed against password-only and fail against an authenticator app and a passkey.

## Watch it done

Ibrahim secures his email account:

1. In his account's **Security** settings he chooses **2-Step Verification** (names vary by provider), and selects **Authenticator app** rather than SMS.
2. He scans the QR code with Aegis, types the 6-digit code to confirm, and downloads the recovery codes.
3. He writes the recovery codes on paper and puts them in a sealed envelope at home.
4. He adds a passkey using his laptop's fingerprint reader, then signs out and back in to test it.
5. On his phone he sets a SIM PIN in the security settings.

## Lab

1. Turn on MFA with an authenticator app or passkey for at least three of your own accounts: your main email, one social media account, and one financial or mobile money account if it offers MFA. Record only the service names and the method used.
2. Save the recovery codes for each one safely offline. Record only "saved" and where (for example "envelope at home"), never the codes.
3. Set a SIM PIN on your phone, or record why you cannot.
4. Using the template `OS/W01/mfa-guide-template.md`, write a one-page MFA guide for KFL staff in plain language: what it is, which method to choose, how to handle recovery codes, and "never approve a sign-in you did not start".
5. Run `lil-check os-w01-m3`. It checks your record and guide and scans for anything that looks like a code or password.

## Your variation

A driver says he gets "loads of sign-in approval requests" on his phone at night and taps Approve to make them stop. Write what you tell him and what he must do now.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: turn on app-based MFA (or a passkey) on at least two important accounts, store the recovery codes safely, and set a SIM PIN — then prove a stolen password alone can no longer get in.

## Workplace note

Most companies now require MFA for email, remote access and any administrator account, and many audits and cyber insurance policies check for it. Phishing-resistant methods (passkeys and security keys) are increasingly required for administrators. LIL's own staff use passkeys.
