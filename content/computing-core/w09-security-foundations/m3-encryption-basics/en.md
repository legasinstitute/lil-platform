---
id: m3-encryption-basics
lang: en
title: "Encryption and hashing basics"
minutes: 150
outcomes:
  - "Explain symmetric and asymmetric encryption, hashing and digital signatures, and where each is used."
  - "Hash files, encrypt and decrypt a file, and verify a signature with standard tools."
  - "Explain why passwords are stored as salted slow hashes."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Sending the payroll file to the accountant

Hawa needs to send the monthly payroll file to our external accountant. Last month it went as a plain email attachment. Also, the accountant asked how she can be sure the file was not changed on the way. Learn the basics of encryption and hashing so we can fix both.

## Concept

**Hashing** turns any data into a fixed-length fingerprint (SHA-256: 64 hex characters). It is **one-way** (you cannot get the data back) and a tiny change gives a completely different hash. Used for: checking downloads (Digital Essentials Week 6), detecting changes (integrity), and **storing passwords**.

**Password storage:** systems store a **salted, slow hash** (bcrypt, scrypt, Argon2), never the password. The **salt** (random, per user) stops identical passwords having identical hashes and defeats precomputed tables; **slow** makes cracking expensive (Online Safety Week 1).

**Symmetric encryption** uses one secret key to encrypt and decrypt (AES). Fast; used for disks (BitLocker, LUKS), files and the bulk of TLS traffic. Problem: how to share the key safely.

**Asymmetric (public-key) encryption** uses a key pair: a **public key** anyone can have, a **private key** only the owner holds. Data encrypted with the public key can only be decrypted with the private key. Used to exchange keys (TLS handshake), for SSH and for email/file encryption (OpenPGP, age).

**Digital signatures**: the owner signs (with the private key) a hash of the data; anyone verifies with the public key. Proves **who** sent it and that it was **not changed**: integrity and authenticity. Used for software, documents (the e-signature tools LIL uses) and certificates.

**Never invent your own cryptography.** Use standard tools and libraries.

**Visual:** the animated short "How encryption and hashing work" (Manim) shows a padlock box for symmetric keys, a mailbox with a public slot for asymmetric keys, fingerprints for hashing, and a wax seal for signatures, each mapped to the real algorithm names.

## Watch it done

On Ubuntu Kwame uses `age` (a simple modern file encryption tool) and `sha256sum`:

```bash
sha256sum payroll-2027-04.xlsx > payroll-2027-04.sha256
age-keygen -o accountant.key        # done once by the accountant; she sends only the public key (age1...)
age -r age1examplepublickey... -o payroll-2027-04.xlsx.age payroll-2027-04.xlsx
# accountant:
age -d -i accountant.key -o payroll.xlsx payroll-2027-04.xlsx.age
sha256sum -c payroll-2027-04.sha256
```

He explains: the hash proves integrity only if it reaches her through a different, trusted channel or is signed; otherwise an attacker could change both. For signatures, he shows `ssh-keygen -Y sign` and `-Y verify` with an SSH key.

## Lab

1. Run `lil-check seed cc-w09` and follow `CC/W09/crypto-exercises.md`:
   - hash three files; change one character in one file and compare hashes;
   - generate an age key pair, exchange public keys with a classmate (or create two key pairs yourself), encrypt a file for them, decrypt one sent to you;
   - sign a file with an SSH key and verify the signature; then change the file and show verification fails;
   - use Python's `hashlib` and `secrets` to show why `sha256(password)` alone is weak (two users with the same password get the same hash) and how a salt changes that.
2. Record commands and results in `CC/W09/crypto-log.md`. Never commit private keys: add them to `.gitignore`.
3. Write five lines for Hawa in `CC/W09/hawa-guidance.md`: how to send the payroll file safely from now on.
4. Run `lil-check cc-w09-m3`.

## Your variation

A developer stores customer passwords encrypted with AES "so we can email them back if they forget". Explain the problem and the right approach.

## Check

Answer the questions in this Mission's check.

## Workplace note

Encryption protects data in transit (TLS, VPN) and at rest (disk, database, backups); key management (who holds keys, rotation, recovery) is usually the hard part. Many data protection laws treat properly encrypted lost data far less seriously than unencrypted data.
