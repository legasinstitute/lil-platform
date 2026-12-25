---
id: m1-how-passwords-are-stolen
lang: en
title: "How attackers guess and steal passwords"
minutes: 90
outcomes:
  - "Explain the four main ways passwords are stolen: guessing, cracking, reuse and phishing."
  - "Judge password strength by length and uniqueness, not by symbols alone."
  - "Check whether an email address appears in a known data breach."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay, KFL safety champion
**Subject:** Three accounts taken over in one month

Fatmata's email, the company Facebook page and a driver's mobile money account were all taken over this month. In each case the password was something like `Kfl2026!` or the person's own name. Before our safety drive starts, I need you to understand exactly how this happens, so we can explain it to people who are not technical.

## Concept

Attackers rarely "hack" a password in the film sense. Almost every stolen account comes from one of four routes:

1. **Guessing.** Names, birthdays, `123456`, `password`, the company name and the year. Attackers try the most common thousand passwords against many accounts at once.
2. **Cracking.** When a website is breached, attackers often get a list of scrambled passwords (called **hashes**). Fast computers can try billions of guesses per second against that list offline, where no lock-out stops them.
3. **Reuse (credential stuffing).** When one site leaks your email and password, attackers try the same pair on email, banking, social media and mobile money. One weak site opens every account that shares the password.
4. **Phishing.** You are tricked into typing your password into a fake page. Strength does not help here; only multi-factor authentication and passkeys do (Mission 3, Week 2).

**What makes a password strong**

- **Length beats complexity.** Each extra character multiplies the number of guesses needed. `Kfl2026!` has symbols but is short and predictable. A **passphrase** of four or more random words, such as `river-candle-mango-ladder`, is far harder to crack and easier to remember.
- **Unique for every account.** Uniqueness defeats reuse attacks completely.
- **Not personal.** Nothing an attacker can find on your social media: names, birthdays, football clubs, phone numbers.

This is not just LIL's opinion — it is the modern standard. The US NIST guidelines (SP 800-63B), which underpin frameworks like ISO 27001 and PCI DSS, now say the same thing the hard way round: make passwords **long**, drop the old "must have a symbol and a capital" composition rules (people just make predictable swaps like `a`→`@`), **stop forcing routine password changes** (change a password when it is breached, not on a calendar), and **screen new passwords against lists of known-breached ones**. Length and uniqueness, checked against breaches — that is the whole game.

Nobody can remember dozens of unique passphrases. That is what a password manager is for (Mission 2).

**Breach checks.** The free service Have I Been Pwned (haveibeenpwned.com) shows whether an email address appears in a known breach. If yours does, change the password on that site and anywhere you reused it.

**Visual:** the linked view "Length vs time to crack" lets you add characters or words to a password and watch the estimated offline cracking time grow, with the assumptions stated (guess rate, character set).

## Watch it done

Ibrahim checks his own accounts:

1. He enters his work email on Have I Been Pwned. It appears in two old breaches from shopping sites.
2. He remembers he used the same password on one of those shops and on his email. He changes the email password first, then the shop.
3. He tries the linked view: `Ibrahim1990` falls in seconds to a common-pattern attack; `harbour-mango-pencil-drum` would take far longer than any attacker will spend.

## Lab

Your Lab Kit puts `OS/W01/password-audit.csv` in your LIL folder with 12 sample passwords taken from the kind KFL staff use (all invented).

1. For each password, write which attack would most likely break it (guessing, cracking, reuse, or "strong") and why.
2. Rewrite the three weakest as passphrases of at least four random words. Do not use any of them for real accounts.
3. Check your own email address on haveibeenpwned.com. Record only "found in N breaches" or "not found", never the passwords involved.
4. Write five plain-language lines Ibrahim can read out at the drivers' morning briefing: how passwords get stolen and the one habit that stops most of it.
5. Run `lil-check os-w01-m1`.

## Your variation

A colleague says: "My password has a capital, a number and a symbol, so it's strong." It is `Kenema@2026`. Write two sentences explaining what is weak about it.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: check your own accounts for breaches, replace a reused or weak password with a unique passphrase, and show you can judge password strength by length and uniqueness.

## Workplace note

Companies increasingly block known-breached and common passwords automatically and require multi-factor authentication instead of frequent forced password changes, following current guidance such as NIST SP 800-63B. Never share a password with IT: genuine IT staff can reset your account without knowing your password.
