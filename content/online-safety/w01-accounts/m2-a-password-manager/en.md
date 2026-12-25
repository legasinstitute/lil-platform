---
id: m2-a-password-manager
lang: en
title: "Set up a password manager"
minutes: 120
outcomes:
  - "Install and set up KeePassXC or Bitwarden with a strong master passphrase."
  - "Generate, store and use unique passwords for real accounts."
  - "Back up the vault and plan for forgetting the master passphrase."
kit: "lil-online-safety@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ibrahim Sesay
**Subject:** Twelve KFL accounts, one notebook

The office keeps the passwords for 12 shared KFL accounts (the website, the Facebook page, the courier portal, the bank portal and more) in a notebook in the top drawer. Everyone knows where it is. Please set up a proper password manager for the office and move the accounts into it, starting with your own practice vault.

## Concept

A **password manager** is an encrypted vault for passwords. You remember one strong **master passphrase**; the manager remembers everything else, generates new random passwords, and fills them in only on the correct website, which also protects you from fake look-alike sites.

**Two good free options**

- **KeePassXC**: open source, works offline, the vault is a single encrypted file you keep and back up yourself. Good when you do not want your vault online.
- **Bitwarden**: open source, syncs across phone and computer through an online account (free tier), end-to-end encrypted. Good when you need passwords on your phone too. Organisations can share vaults with permissions.

**The master passphrase** must be strong, unique and never written in the same place as the device: five or more random words. If you forget it, the vault cannot be opened, by you or anyone else. Write it on paper once, seal it, and store it somewhere safe at home (or, for a company vault, in the safe with a second person).

**Shared company accounts** belong in a shared vault (for example a Bitwarden organisation collection) where access is given per person and removed when people leave, not in a notebook or a group chat. Where possible, give each person their own login instead of sharing one.

**Back up the vault.** KeePassXC: copy the `.kdbx` file to a second place (Week 4 covers backups). Bitwarden: export an encrypted backup occasionally.

**Visual:** the step-through "What the manager does when you log in" shows the vault unlocking, matching the website address, filling the password, and refusing to fill on a look-alike address.

## Watch it done

Ibrahim sets up KeePassXC on Windows:

1. Installs it with `winget install --id KeePassXCTeam.KeePassXC` (on Ubuntu: `sudo apt install keepassxc`).
2. **Database > New Database**, name `ibrahim.kdbx`, keeps the default encryption settings, and sets a five-word master passphrase.
3. **Entries > New Entry** for his email: URL, username, and the **generate password** button (dice icon) set to 24 characters.
4. He logs out of his email, then logs back in by copying the password from KeePassXC (**Ctrl + C** in the entry; it clears the clipboard after a few seconds).
5. He copies `ibrahim.kdbx` to a USB stick kept at home.

## Lab

Run `lil-check seed os-w01` first. It creates `OS/W01/kfl-accounts.csv`: 12 invented KFL accounts with practice usernames.

1. Install KeePassXC or Bitwarden from an official source (Digital Essentials Week 6 if you need a refresher).
2. Create a practice vault called `kfl-practice` with a new master passphrase you have never used.
3. Add all 12 KFL practice accounts with generated passwords of at least 20 characters, the right URL, and a group or folder per type (social media, finance, logistics portals).
4. Move at least three of your own real accounts into a personal vault (separate from the practice vault), changing any reused password. Record only the number moved.
5. Make one backup of each vault and write down where it is (not the passphrase).
6. Export the practice vault's entry list as CSV **without passwords** (KeePassXC: export to CSV, then delete the password column; or list titles and URLs by hand) and save it as `OS/W01/vault-entries.csv`.
7. Run `lil-check os-w01-m2`. It checks the entry list and scans for any password values.

## Your variation

The office manager says: "If everything is in one vault and someone gets the master password, they get everything. The notebook is safer." Write a short, fair reply.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: set up a password manager with a strong master passphrase, move at least three real accounts to unique generated passwords, back up the vault, and plan for a forgotten master passphrase.

## Workplace note

Many companies provide an approved password manager and forbid storing work passwords in browsers or personal apps. When someone leaves, the access to shared vault items is removed and the shared passwords they knew are changed. That leaver process is impossible with a notebook.
