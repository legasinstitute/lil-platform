---
id: m1-auth
lang: en
title: "Authentication done right"
minutes: 150
outcomes:
  - "Explain why authentication failures are a top risk and how they happen."
  - "Store passwords correctly with a strong, slow, salted hash."
  - "Defend login against brute force, enumeration, and credential stuffing, and add MFA."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Prove who users are, securely

Authentication — proving who a user is — is a top target and is often done wrong. Learn to do it right: store passwords correctly (slow, salted hashing, never plaintext or MD5), defend the common attacks (brute force, enumeration, credential stuffing), and add MFA. Then fix a practice app's authentication to that standard and explain *why* each choice is correct.

## Before you begin

You work in your practice app's login and registration code. The examples use Python; the principles are identical everywhere.

```console
$ python3 -c "import hashlib; print(hashlib.md5(b'hunter2').hexdigest())"
2ab96390c7dbe3439de74d0c9b0b1767     # FAST + unsalted: every user with this password shares it
$ pip install --break-system-packages bcrypt argon2-cffi   # the correct tools
```

The one idea to hold: **store passwords so that a leaked database is still useless to the attacker, and build login so that a guessed password is still not enough.** Those two sentences name the whole mission. The first is about storage: a **slow, salted** password hash (bcrypt or argon2) means that even if the database leaks, cracking the hashes is infeasible — unlike a fast, unsalted MD5/SHA, which falls to off-the-shelf tools in minutes. The second is about the login flow: rate limiting and lockout blunt brute force, not leaking whether an account exists blunts enumeration, and **multi-factor authentication** means a stolen or guessed password alone does not grant access. Defence in depth: assume each layer can fail and make the next one hold.

## Concept

Authentication failures are an OWASP Top 10 category because the mistakes are common and severe.

### Store passwords correctly

Never store plaintext, and never use a **fast** hash (MD5, SHA-1, SHA-256) for passwords. Fast hashes are designed for speed, which is exactly what a cracker wants — billions of guesses per second — and without a **salt**, identical passwords produce identical hashes, so one cracked hash cracks every user who shares it:

```python
import hashlib
hashlib.md5(b"hunter2").hexdigest()   # WRONG: fast, unsalted -> same for every "hunter2" user
```

Use a **slow, salted** password hash built for the job — bcrypt or argon2 — which bakes in a random per-password salt and a tunable work factor:

```python
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))   # store `hashed`
# at login:
ok = bcrypt.checkpw(attempt.encode(), hashed)                         # True / False
```

The salt makes two users with the same password store different hashes; the work factor makes each guess expensive, so offline cracking is infeasible even if the database leaks.

| Property | MD5 / SHA-256 | bcrypt / argon2 |
|---|---|---|
| Speed | billions/sec (bad) | tuned slow (good) |
| Salt | none (you must add) | built in, per password |
| Work factor | fixed | tunable as hardware improves |
| Fit for passwords | no | yes |

### Defend the login flow

| Attack | Defence |
|---|---|
| Brute force (many guesses, one account) | rate limiting; lockout/backoff after N failures |
| Credential stuffing (leaked passwords reused) | MFA; check against breached-password lists; rate limit by IP/account |
| Username enumeration (does this account exist?) | identical response and timing for "no such user" and "wrong password" |
| Stolen/guessed single factor | **MFA** — a second factor the attacker does not have |

Enumeration is subtle: if "unknown user" returns instantly and "wrong password" takes 200 ms (because you ran bcrypt), the timing leaks which usernames are real. Run the hash check even for unknown users, and return the same generic "invalid credentials" message.

## Watch it done

Hawa opens the practice app and finds passwords stored as unsalted MD5. "If this database leaks, every account is cracked by tea-time," she says — and shows two users with password `hunter2` sharing the identical hash. She switches storage to bcrypt (`hashpw`/`checkpw`), so the two now differ and each guess is slow. Then she fixes the login flow: a rate limit after five failures, MFA via a TOTP app, and a single generic "invalid email or password" message with a constant-time path so unknown and known usernames are indistinguishable. "Leaked DB: still useless. Guessed password: still stopped by MFA. That is the standard."

## Lab

1. **Find** how the practice app stores passwords and handles login.
2. **Fix storage**: replace plaintext/fast hashing with bcrypt or argon2 (salted, tunable work factor); migrate existing users on next login.
3. **Fix the flow**: add rate limiting/lockout, a generic constant-time login response (no enumeration), and MFA (TOTP).
4. **Verify** (same password → different stored hashes; lockout triggers; unknown vs wrong-password responses are indistinguishable) and commit with an explanation of why fast hashes are dangerous.

**Try it yourself:** hash the same password twice with bcrypt and confirm the two stored values differ (the salt), then confirm `checkpw` still verifies both. Then hash it twice with MD5 and confirm the two values are identical. Seeing the salt make identical passwords store differently is the concrete reason "salted" matters.

## Common mistakes

- Any fast hash for passwords (MD5/SHA family), even salted — they are too fast; use bcrypt/argon2.
- Rolling your own hashing or "encrypting" passwords. Passwords are *hashed* (one-way), not encrypted (reversible), with a vetted library — never a home-made scheme.
- Different responses for unknown user vs wrong password (message or timing) — that is username enumeration; make them identical.
- Lockout with no backoff or only per-account — attackers rotate accounts/IPs; combine account and IP limits with exponential backoff, and beware lockout becoming a denial-of-service on real users.
- Treating MFA as optional polish. For anything valuable, MFA is the control that holds when a password is guessed or phished; design for it.

## Go deeper

Password storage has a migration pattern worth knowing: you usually cannot re-hash everyone at once (you do not have their plaintext), so you **upgrade on next login** — when a user logs in, verify against the old hash, and if it verifies, re-hash with bcrypt/argon2 and store the new value. Over a login cycle the whole user base moves to strong hashing with no password resets. The same pattern upgrades a bcrypt work factor as hardware gets faster.

MFA itself has a hierarchy: SMS codes are better than nothing but phishable and SIM-swappable; TOTP authenticator apps are stronger; hardware security keys (WebAuthn/passkeys) resist phishing entirely because the key checks the site's origin. Passkeys are increasingly the direction of travel because they remove the password as a shared secret altogether — the thing that cannot leak is the thing you never stored.

**Think it through:** a teammate says "we salt *and* MD5 our passwords, so we are fine." Are they? *(No. The salt defeats precomputed rainbow tables and stops identical passwords sharing a hash, which is necessary — but MD5 is still far too *fast*, so an attacker with the leaked salted hashes can still brute-force billions of guesses per second per hash and crack weak passwords quickly. Salting is required but not sufficient; the hash must also be slow and tunable, which is why bcrypt/argon2 — salt plus deliberate slowness plus a work factor — are the standard, not "salted MD5".)*

## Check yourself

1. Why is a fast hash (MD5/SHA-256) wrong for passwords even if salted?
2. What does a per-password salt prevent?
3. How does username enumeration leak, and how do you close it?
4. Why is MFA the control that matters most when a password is compromised?
5. How do you migrate existing users to strong hashing without their plaintext?

**Answers.**
1. Because fast means an attacker can try billions of guesses per second against a leaked hash; the hash must be deliberately slow (tunable work factor), which salting alone does not provide.
2. It stops identical passwords producing identical hashes (so one crack does not crack everyone) and defeats precomputed rainbow-table attacks.
3. Through different messages or response *timing* for "no such user" vs "wrong password"; close it with an identical generic message and a constant-time path (run the hash check even for unknown users).
4. Because it requires a second factor the attacker does not have, so a stolen or guessed password alone does not grant access — the next layer holds when the first fails.
5. Upgrade on next login: verify against the old hash, and if it verifies, re-hash with bcrypt/argon2 and store the new value — over a login cycle everyone moves across with no resets.

## Your variation

Explain why "we hash passwords with salted SHA-256" is still not good enough, and what specifically you would change — naming the property (speed/work factor) that SHA-256 lacks for password storage.

## Workplace note

Correct password storage and a hardened login flow are among the first things reviewed in any security assessment, because authentication is where attackers aim first and where mistakes are both common and catastrophic. Being able to say "leaked database: still useless; guessed password: still stopped by MFA" — and show the bcrypt/argon2 and MFA code that makes it true — is core secure-coding competence every team needs.
