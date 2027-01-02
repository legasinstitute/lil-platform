---
id: m1-crypto-use
lang: en
title: "Using cryptography correctly"
minutes: 150
outcomes:
  - "Protect data in transit and at rest."
  - "Use crypto libraries correctly."
  - "Avoid common crypto mistakes."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Protect data the right way

We ship an app that handles things people trust us with — login credentials, a card's last four digits, a customer's phone number. Somewhere along the way that data crosses a network and lands in a database. Both of those are places an attacker looks. Cryptography is how we protect it — but only when it is used correctly. Misuse, not absence, is the usual cause of real-world crypto failures: a good algorithm wired up the wrong way is a lock with the key taped to the door.

Your job this week is to learn to protect **data in transit** (TLS) and **data at rest** (encryption), to use well-reviewed crypto libraries the way they are meant to be used, and to recognise the classic mistakes before they reach production. By the end you will fix an app's data protection and be able to explain, in plain words, why each fix is correct.

## Before you begin

You need Python 3 and the `cryptography` package, which is the standard, well-reviewed library we use throughout this lesson. Install it into your practice environment:

```bash
python3 -m pip install --user cryptography
python3 -c "from cryptography.hazmat.primitives.ciphers.aead import AESGCM; print('crypto ready')"
```

You should be comfortable running a short Python script and reading its output. You do **not** need any mathematics: the entire point of this lesson is that you never implement a cryptographic algorithm yourself. You call a vetted one correctly. Keep a scratch file open; every block below is meant to be run.

One piece of vocabulary up front. A **key** is the secret that makes encryption reversible only for whoever holds it. A **nonce** (or IV) is a non-secret value that must be *unique per message* so that encrypting the same data twice does not produce the same ciphertext. Losing control of either is how most misuse happens.

## Concept

You do not invent cryptography. You select a standard primitive and use it correctly. Three rules cover almost everything you will meet as an application developer.

**Data in transit must use TLS.** Anything sensitive — credentials, tokens, personal data — travels over HTTPS, never plain HTTP. On the wire, plain HTTP is readable by anyone between the user and your server: the coffee-shop Wi-Fi, the ISP, a compromised router. TLS encrypts that channel and authenticates the server with a certificate. At the application level your job is to *enforce* it: redirect HTTP to HTTPS, set HSTS, and refuse to send secrets over an unverified connection.

**Sensitive data at rest should be encrypted** with a vetted library, so that a stolen database file or backup is not an instant breach. "At rest" means on disk: the database, log files, backups, object storage.

**Use standard, well-reviewed libraries and algorithms correctly, and never roll your own.** This is the cardinal rule. Correct cryptography is extraordinarily hard to get right; the libraries you will use have been reviewed by specialists for years. Your homemade cipher has been reviewed by nobody.

Within "use it correctly" live the classic failures: choosing a **broken or weak algorithm** (MD5 or SHA-1 for security, DES, RC4); **misusing a good library** (ECB mode, a reused nonce, a hardcoded key); and **confusing hashing with encryption**. Hashing is one-way — you cannot get the input back — and is for passwords and integrity. Encryption is reversible with a key and is for data you must recover later. Reaching for the wrong one is a mistake that looks like it works right up until it matters.

The table below is the decision you make most often.

| You need to…                                  | Use                                  | Not                          |
|-----------------------------------------------|--------------------------------------|------------------------------|
| Store passwords for later checking            | Password hash (bcrypt/argon2/PBKDF2) | Encryption, plain SHA-256    |
| Protect data you must read back               | Authenticated encryption (AES-GCM)   | A hash (it's one-way)        |
| Detect tampering of a message                 | HMAC or an AEAD tag                   | A plain hash, no key         |
| Protect data crossing a network               | TLS / HTTPS                           | Plain HTTP, custom "encoding"|
| Derive a key from a password                  | A KDF (PBKDF2/argon2/scrypt)          | The password bytes directly  |
| Generate a key or nonce                       | `os.urandom` / library CSPRNG         | `random`, a timestamp, a counter you reset |

Keep that table beside you as you work. Most crypto incidents are one row read wrong.

The second table is the one you reach for when you are reading existing code and need to know whether an algorithm is safe to keep. Algorithms age; some that were standard a decade ago are now broken.

| Algorithm / mode  | Use it for                         | Status                                    |
|-------------------|------------------------------------|-------------------------------------------|
| AES-GCM / ChaCha20-Poly1305 | Encrypting data at rest / in transit | Preferred — authenticated (AEAD)   |
| AES-CBC + HMAC    | Encryption when AEAD is unavailable | OK if assembled correctly (prefer AEAD)   |
| RSA-OAEP / ECDH   | Key exchange / wrapping keys        | Fine for their jobs, not bulk data        |
| SHA-256 / SHA-3   | Integrity, fingerprints             | Fine (not for passwords — too fast)       |
| bcrypt / argon2 / PBKDF2 | Password storage             | Preferred for passwords (slow, salted)    |
| AES-ECB           | —                                   | Never — leaks structure                   |
| MD5 / SHA-1       | —                                   | Broken for security — do not use          |
| DES / 3DES / RC4  | —                                   | Dead — remove on sight                    |

If you find a row from the bottom three in the codebase, that is a finding on its own, and it is worth raising even when the surrounding code looks careful — a single broken primitive undermines everything built on top of it. When in doubt about a row, treat the weaker reading as true until you have confirmed otherwise.

## Watch it done

Hawa opens a service that stores customer records. Two problems jump out: a field of sensitive data is written to the database in the clear, and one endpoint accepts plain HTTP. She narrates as she fixes them.

"First, the right primitive for the right job. These are records I need to read back, so I encrypt them — I do **not** hash them, because a hash is one-way and I could never recover the data. For passwords it would be the opposite." She reaches for authenticated encryption, AES-GCM, which both hides the data and detects tampering:

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = AESGCM.generate_key(bit_length=256)   # 256-bit key, kept in a secret store
aes = AESGCM(key)

nonce = os.urandom(12)                       # 96-bit nonce, UNIQUE per message
ct = aes.encrypt(nonce, b"patient record 42", b"ctx-v1")  # b"ctx-v1" = associated data
pt = aes.decrypt(nonce, ct, b"ctx-v1")
print("decrypted:", pt.decode())
```

```text
decrypted: patient record 42
```

"The nonce is not a secret, but it must be unique for every message under the same key. I generate it fresh with `os.urandom` and store it next to the ciphertext. The last argument, the associated data, is not encrypted but is authenticated — if someone swaps the record into another context, decryption fails." She proves the tamper check by flipping one bit of the ciphertext:

```python
bad = ct[:-1] + bytes([ct[-1] ^ 1])          # flip one bit
try:
    aes.decrypt(nonce, bad, b"ctx-v1")
except Exception as e:
    print("tamper rejected ->", type(e).__name__)
```

```text
tamper rejected -> InvalidTag
```

"Authenticated encryption means I find out when data has been altered, instead of silently decrypting garbage. That `InvalidTag` is the library doing its job."

Next she shows *why* mode matters, by demonstrating the single most common library misuse: **ECB mode**. ECB encrypts each block independently, so identical input blocks produce identical output blocks — the structure of the data leaks straight through.

```python
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import os

block = b"A" * 16            # one AES block is 16 bytes
plaintext = block * 3        # three identical blocks
k = os.urandom(32)

enc = Cipher(algorithms.AES(k), modes.ECB()).encryptor()
c = enc.update(plaintext) + enc.finalize()
for i in range(0, len(c), 16):
    print(c[i:i+16].hex())
```

```text
9a657a49f33941d05cae333c696f4749
9a657a49f33941d05cae333c696f4749
9a657a49f33941d05cae333c696f4749
```

"Three identical ciphertext blocks. An attacker who never recovers the key still sees exactly where the data repeats — that is how the famous 'ECB penguin' image stays visible after 'encryption'. Now watch GCM with a fresh nonce each time do the opposite":

```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
g1 = AESGCM(k).encrypt(os.urandom(12), plaintext, None)
g2 = AESGCM(k).encrypt(os.urandom(12), plaintext, None)
print("same plaintext, identical ciphertext?", g1 == g2)
```

```text
same plaintext, identical ciphertext? False
```

"Same key, same data, different ciphertext — because the nonce changed. That is what correct use looks like."

Finally she enforces transit security at the application edge, redirecting any plain-HTTP request to HTTPS and telling browsers to stick to HTTPS with HSTS:

```python
# Flask example: enforce TLS at the app edge
from flask import Flask, request, redirect

app = Flask(__name__)

@app.before_request
def force_https():
    if request.headers.get("X-Forwarded-Proto", "http") == "http":
        return redirect(request.url.replace("http://", "https://", 1), code=301)

@app.after_request
def hsts(resp):
    resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return resp
```

"TLS on the wire, vetted authenticated encryption at rest, and the right primitive for each job. Never roll your own, and never misuse the library. That is almost all of application cryptography."

## Lab

You will fix the data protection in the practice app.

1. **Find the weaknesses.** Read the app for three things: sensitive data sent over plain HTTP, sensitive data written to storage or logs in the clear, and any weak or misused crypto (MD5/SHA-1 used for security, ECB mode, a reused or fixed nonce, a hardcoded key).
2. **Fix transit.** Enforce HTTPS: redirect HTTP to HTTPS and add HSTS, as in *Watch it done*. Make sure no credential or sensitive value is ever sent over plain HTTP.
3. **Fix at rest.** Encrypt the sensitive-at-rest data with AES-GCM from the `cryptography` library, a unique `os.urandom(12)` nonce per record stored alongside the ciphertext, and the key loaded from a secret store (next lesson) — never hardcoded.
4. **Use the right primitive.** Confirm passwords are *hashed* (bcrypt/argon2/PBKDF2 — W3), and recoverable data is *encrypted*. Fix any place the two are confused.
5. **Verify and commit.** Show a round-trip (encrypt then decrypt) working, show the tamper check rejecting altered data, and commit. In your note, state the "never roll your own" rule in your own words and name one classic misuse you found and removed.

**Try it yourself:** before you touch the app, run every block in *Watch it done* in your scratch file and predict each output before you see it. You will not trust a fix you do not understand.

## Common mistakes

- **Rolling your own crypto.** XOR with a repeated key, a "secret" character-shuffle, base64 called "encryption" — all trivially broken. Base64 is encoding, not encryption; anyone can reverse it.
- **ECB mode.** The default-looking mode that leaks structure, as shown above. Use an authenticated mode (AES-GCM) instead.
- **Reusing a nonce/IV** under the same key. With GCM this is catastrophic — it can reveal the plaintext and forge messages. Generate a fresh nonce per message.
- **Confusing hashing and encryption.** Hashing a credit-card number you need to charge later means you can never read it back. Encrypting a password instead of hashing it means a key leak exposes every password.
- **Weak algorithms for security.** MD5 and SHA-1 are broken for security use; DES and RC4 are dead. Use SHA-256+ for integrity and a proper password hash for passwords.
- **Plain HTTP for anything sensitive.** "It's only internal" is how credentials leak on a flat network. Enforce TLS everywhere sensitive data moves.
- **A weak random source.** `random.random()` is predictable. Keys and nonces come from `os.urandom` or the library's generator.

## Go deeper

AES-GCM is an **AEAD** cipher — Authenticated Encryption with Associated Data. The "authenticated" part produces a tag that detects any change to the ciphertext *or* the associated data, which is why the bit-flip above raised `InvalidTag`. Prefer AEAD modes over older "encrypt then separately MAC" constructions you might assemble by hand; assembling them yourself is exactly the kind of roll-your-own that goes wrong.

A subtlety worth knowing: GCM's 96-bit nonce space is large but not infinite, and the danger is *reuse*, not exhaustion. For high-volume systems, teams use a deterministic nonce scheme or rotate keys; for an application handling ordinary request volumes, a fresh `os.urandom(12)` per message is correct and simple.

If you want to store encrypted blobs with the least chance of misuse, the library's `Fernet` recipe bundles AES-CBC with an HMAC and versioning behind one call — a good default when you do not need the fine control GCM gives. The lesson used GCM so you can *see* nonces and associated data; Fernet hides them safely.

For key management — where keys live, how they rotate, how they are kept away from the data they protect — see W6.2 (secrets) and W6.3 (the end-to-end data project). Encryption is only as strong as the secrecy of the key.

**A safe default: Fernet.** When you do not need GCM's fine control, the library's `Fernet` recipe is the lowest-misuse option — it bundles a vetted cipher, a MAC, and a timestamp behind two calls, and there is no nonce for you to get wrong:

```python
from cryptography.fernet import Fernet
key = Fernet.generate_key()          # store this in a secret manager
f = Fernet(key)
token = f.encrypt(b"phone:+23276000000")
print("round-trip:", f.decrypt(token).decode())
```

```text
round-trip: phone:+23276000000
```

Reach for `Fernet` first for "encrypt this blob and read it back later"; reach for `AESGCM` only when you genuinely need associated data or control over the nonce.

**Comparing secrets safely.** When you compare a user-supplied token or MAC against the real one, use a constant-time comparison. A naive `==` returns faster when the first bytes differ, and that timing difference can leak the secret byte by byte:

```python
import hmac
real = "a" * 32
print("equal:", hmac.compare_digest(real, "a" * 32))
print("differ:", hmac.compare_digest(real, "a" * 31 + "b"))
```

```text
equal: True
differ: False
```

`hmac.compare_digest` takes the same time whether the values match on the first byte or the last. Use it for tokens, MAC tags, and password-reset codes — anywhere an attacker controls one side of the comparison.

**A memory-hard KDF.** When deriving a key from a password, `scrypt` and `argon2` add memory cost on top of time cost, which makes brute-forcing on GPUs far harder than PBKDF2 alone:

```python
import os
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
salt = os.urandom(16)
key = Scrypt(salt=salt, length=32, n=2**14, r=8, p=1).derive(b"passphrase")
print("scrypt key (hex, first 16):", key.hex()[:16])
```

```text
scrypt key (hex, first 16): 2245d68b4920aaae
```

### Scenario: the "encrypted" export that wasn't

A team shipped a feature that exported customer records "encrypted". Months later a review found the export used AES in ECB mode with a key hardcoded in the exporter. Two failures stacked: ECB leaked which records were identical (useful to an attacker profiling the data), and the hardcoded key meant anyone with the source could decrypt every export ever made. The fix was exactly this lesson: switch to AES-GCM (or Fernet) with a unique nonce per export, move the key into the secrets manager, and rotate the old key because it had been in source control. The feature looked encrypted the whole time — the demo decrypted fine — which is precisely why crypto misuse survives to production. Only someone who knew to check the *mode* and *where the key lived* could see it.

## Check yourself

1. You must store customers' phone numbers and later display them to the customer. Hash or encrypt? **Answer:** Encrypt — you need to read them back, and hashing is one-way.
2. Why is ECB mode dangerous even though it uses AES? **Answer:** It encrypts each block independently, so identical plaintext blocks become identical ciphertext blocks, leaking the data's structure.
3. Is a nonce a secret? **Answer:** No — but it must be *unique* per message under a given key. Store it with the ciphertext.
4. A colleague base64-encodes a token and calls it encrypted. Correct? **Answer:** No. Base64 is reversible encoding with no key; it provides no confidentiality.
5. What does the `InvalidTag` error during AES-GCM decryption tell you? **Answer:** The ciphertext or associated data was altered (or the wrong key/nonce was used) — authenticated encryption detected tampering.

## Your variation

Write a short, plain-language explanation of the difference between hashing and encryption, and when each is the right tool. Include one concrete example of each from the practice app (one value you would hash, one you would encrypt) and say why. Commit it with your fix.

## Workplace note

Using cryptography correctly — TLS in transit, vetted libraries at rest, the right primitive for each job, and never rolling your own — is the difference between data that is protected and data that only looks protected. Crypto misuse is one of the most common findings in real security reviews precisely because the code compiles and the demo works; the flaw is invisible until an attacker finds it. An engineer who can read the decision table above, spot ECB or a reused nonce, and explain why a hash is not encryption is doing security work that pays off on every system they touch.
