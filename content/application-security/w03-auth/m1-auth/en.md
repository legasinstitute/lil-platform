---
id: m1-auth
lang: en
title: "Authentication done right"
minutes: 150
outcomes:
  - "Explain authentication weaknesses."
  - "Store passwords correctly."
  - "Apply strong authentication practices."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Prove who users are, securely

Authentication — proving who a user is — is a top target and often done wrong. Learn to do it right: store passwords correctly (hashed, never plaintext or weakly), defend against the common attacks, and apply modern authentication practices, fixing an app's auth.

## Concept

Authentication failures are an OWASP top category because the mistakes are common and severe. Core defences: **never store passwords in plaintext or with fast/weak hashing** — use a strong, slow, salted password hash (bcrypt, argon2) designed to resist cracking; **defend against brute force** (rate limiting, lockout); support **multi-factor authentication**; and avoid leaking whether an account exists. The principle is that even if your database leaks, properly hashed passwords stay hard to crack, and even if a password is guessed, MFA holds. You fix an app's authentication to these standards — understanding why fast hashes (MD5, SHA) are dangerous for passwords and slow salted ones are correct.

## Watch it done

Hawa finds passwords stored with a fast hash — crackable in bulk if leaked — and fixes it to argon2 (slow, salted). She adds rate limiting against brute force and makes error messages not reveal whether an account exists. 'Assume the database will leak,' she says. 'Proper password hashing means even then the passwords hold. That's defence that survives the worst day.'

## Lab

1. Identify an authentication weakness in an app (weak/plaintext password storage, no rate limiting).
2. Fix password storage with a strong, slow, salted hash (bcrypt/argon2).
3. Add brute-force defence (rate limiting/lockout) and avoid account-existence leaks.
4. Verify and commit, explaining why slow salted hashing is correct.

## Your variation

Explain why a fast hash (MD5/SHA-256) is wrong for passwords even with a salt, and what slow hashing achieves.

## Workplace note

Correct authentication — strong password hashing, brute-force defence, MFA — is critical secure-coding knowledge. Auth failures lead directly to account takeover and breaches, and doing it right protects users even when other defences fail.
