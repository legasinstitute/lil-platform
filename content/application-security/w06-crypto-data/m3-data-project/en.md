---
id: m3-data-project
lang: en
title: "Project: protect sensitive data across an app"
minutes: 150
outcomes:
  - "Protect data end to end."
  - "Apply crypto and secrets correctly."
  - "Document the data-protection posture."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Protect the data that matters

This is the week's project, and it is the point of much of the course: breaches are, in the end, about data. Someone gets to data they should not have, on the wire or in storage, and that is the incident. So this project asks you to protect the sensitive data in a practice app **end to end** — TLS everywhere, sensitive data encrypted at rest with keys managed properly, secrets handled safely, and no more sensitive data collected, logged, or exposed than the app actually needs. Then you document it as a data-protection posture, including the risk that remains.

You will pull together W6.1 (using cryptography correctly) and W6.2 (secrets) into one coherent defence, and produce portfolio piece #18: a real, verified, documented data-protection implementation. This is the capstone of the data-protection week, and it is deliberately integrative: the individual skills you have practised only deliver their value when they are combined on the same system, in the right order, with the gaps between them closed. Treat it as the piece you would show an employer to prove you can protect data in production, not just in a tutorial.

## Before you begin

You need Python 3, the `cryptography` package, and `git`. You should have completed W6.1 and W6.2, because this project assumes you can encrypt with AES-GCM and inject a secret at runtime. Set the key the way a real app would — from the environment, never the source:

```bash
export APP_KEY="demo-passphrase"     # real app: a secrets manager supplies this
python3 -c "import os; assert os.environ.get('APP_KEY'); print('key available from env')"
```

Work in the practice app's repo on a branch. Keep the real `.env` git-ignored and commit a `.env.example` with `CHANGE_ME` placeholders, exactly as in W6.2.

## Concept

End-to-end data protection is five moves made together. Miss one and the others leak around it.

**Map the sensitive data.** You cannot protect what you have not named. List every sensitive field the app holds or handles — credentials, personal data, financial identifiers — and, for each, where it travels and where it rests.

**TLS everywhere.** Nothing sensitive crosses a network over plain HTTP, internal hops included. This is the in-transit half.

**Encrypt sensitive data at rest** with a vetted cipher (AES-GCM), and **manage the keys properly**: the key is *not* stored next to the data it protects and *not* hardcoded. A database dump should not contain both the ciphertext and the key to read it — that is the most common way at-rest encryption is defeated. Keys come from a secret store, separate from the data.

**Manage secrets safely** (W6.2): out of code, injected at runtime, least privilege, rotated if exposed.

**Minimise the data.** The sensitive data you never collect, never log, and never store cannot leak. Data minimisation is the cheapest control there is: drop the field you do not need, redact the log line, shorten the retention. It directly shrinks the blast radius of any breach.

Then you write the **posture**: what sensitive data exists, how each item is protected in transit and at rest, how keys and secrets are handled, and the **residual risk** — the exposure that remains after your controls, stated honestly so whoever owns the system can decide about it.

These five moves are not independent fixes you can pick from; they are layers that only work together. TLS without at-rest encryption protects the wire and leaves the database open. At-rest encryption with the key stored beside the data protects nothing, because a single dump takes both. Perfect key management on data you should never have collected still leaves you holding a liability. And the best-protected system with no written posture is one nobody can reason about — when an incident or an audit comes, "we think it's encrypted" is not an answer. The discipline of the project is to make each move *and* to make them fit, then to write down the result so the protection is legible to someone who did not build it. That last part is what turns a pile of good decisions into something an organisation can stand behind.

| Sensitive item      | In transit | At rest                    | Key / secret handling            | Minimisation                 |
|---------------------|------------|----------------------------|----------------------------------|------------------------------|
| Password            | TLS        | Password hash (one-way)    | No key needed (hashed)           | Never logged                 |
| Card last-4         | TLS        | AES-GCM encrypted          | Key in secret store, not with DB | Store last-4 only, not PAN   |
| Phone number        | TLS        | AES-GCM encrypted          | Key in secret store              | Collect only if needed       |
| Session token       | TLS        | Hashed reference in store  | Signing key in secret store      | Short TTL; redacted in logs  |
| API / DB credential | n/a        | Not in app data at all     | Secrets manager, least privilege | Not in code, config, or logs |

The posture also records what you could *not* fully close. A residual-risk register makes that explicit so the system's owner can decide about each line.

| Residual risk                       | Why it remains                      | Mitigation (not elimination)        |
|-------------------------------------|-------------------------------------|-------------------------------------|
| Key in process memory at runtime    | The app must decrypt to use data    | Host hardening; key rotation        |
| Backups contain ciphertext          | Backups copy the encrypted store    | Encrypt backups; guard backup keys  |
| Admins can read decrypted data      | Operations need some access         | Least privilege; audit logging      |
| Third-party processor sees the data | The feature requires sending it     | Contract + TLS; send the minimum    |

## Watch it done

Hawa works the five moves in order on the practice app. First she maps the sensitive data into the table above, so every item has an owner and a plan. Then TLS is enforced at the edge (the redirect + HSTS pattern from W6.1), so nothing sensitive moves over plain HTTP.

For at-rest protection she makes the key-management point concrete. The encryption key is derived from a secret supplied by the environment, and lives in memory only — it is never written into the database beside the data it protects:

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

# Key comes from the environment / secrets manager — NOT from the database, NOT hardcoded
passphrase = os.environ["APP_KEY"].encode()
salt = b"\x00" * 16                      # real app: a stored per-deployment salt
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                 salt=salt, iterations=600_000).derive(passphrase)

def protect(value: str) -> bytes:
    nonce = os.urandom(12)               # unique per record
    return nonce + AESGCM(key).encrypt(nonce, value.encode(), None)  # store nonce WITH ciphertext

def reveal(box: bytes) -> str:
    nonce, body = box[:12], box[12:]
    return AESGCM(key).decrypt(nonce, body, None).decode()

box = protect("card-last4:4417")         # this is what lands in the DB
print("round-trip:", reveal(box))
```

```text
round-trip: card-last4:4417
```

"The row in the database holds `box` — nonce plus ciphertext — and nothing else," she says. "The key is not in that row, not in any row, not in the code. It comes from `APP_KEY` in the environment. So a stolen database dump is ciphertext with no key: the encryption actually protects something. That is what 'keys separate from data' means in practice."

Then minimisation. She finds the app logging a full record on every write, and cuts the sensitive fields out of the log entirely:

```python
# BEFORE — sensitive data leaks into logs
log.info("saved customer %r", customer)          # phone, card last-4, everything

# AFTER — log an identifier, never the sensitive payload
log.info("saved customer id=%s", customer.id)    # enough to trace, nothing sensitive
```

"The data you do not log cannot leak from the logs," she says. "Same with collection — I dropped a 'date of birth' field the app never actually used. You cannot breach what you do not hold."

Finally she writes the posture, ending with the residual risk stated plainly:

```text
Data-protection posture (practice app)
- Sensitive data: password, card last-4, phone, session token  (mapped above)
- In transit: TLS enforced on all endpoints; HTTP -> HTTPS redirect + HSTS
- At rest: passwords hashed (argon2); card last-4 and phone AES-GCM encrypted
- Keys: derived from APP_KEY in the secrets manager; never stored with the data
- Secrets: injected at runtime, least privilege, rotation on exposure; CI secret scan
- Minimisation: DOB field removed; sensitive fields stripped from logs; token TTL 30m
- Residual risk: a live process holds the key in memory, so host compromise at runtime
  could expose decrypted data; mitigated by host hardening and key rotation, not eliminated.
```

"Breaches are about data," she says. "Protect it in transit and at rest, manage the keys so a dump is useless, hold as little as possible, and write down what risk is left. Then even a breach exposes far less than it would have."

## Lab

You will implement and document end-to-end data protection for the practice app. Work the five moves in order and keep the evidence.

1. **Map the sensitive data.** Build the data-map table for the app: every sensitive item, where it travels, where it rests.
2. **TLS everywhere.** Enforce HTTPS on all endpoints (redirect + HSTS); confirm nothing sensitive uses plain HTTP.
3. **Encrypt at rest with key management.** Encrypt the sensitive-at-rest fields with AES-GCM, a unique nonce stored with each record, and the **key supplied from a secret store / environment, never stored with the data and never hardcoded**. Show a round-trip working.
4. **Manage secrets.** Apply W6.2: secrets injected at runtime, least privilege, rotation noted for anything exposed, a scan in place.
5. **Minimise.** Remove sensitive fields from logs, and drop at least one sensitive field the app collects but does not need.
6. **Document the posture.** Write the posture (as in *Watch it done*), ending with an honest **residual risk** statement. Commit the implementation and the posture together.

**Try it yourself:** after step 3, dump the row your app stores and confirm by eye that it contains only nonce + ciphertext and no readable sensitive value and no key. If you can read the data or find the key in the dump, the at-rest protection is not done yet.

## Common mistakes

- **Storing the key with the data.** Key in the same database, same config, or hardcoded near the ciphertext — then a single dump defeats the encryption. Keep keys in a secret store, separate from data.
- **Protecting transit or rest but not both.** TLS with a plaintext database, or encryption over plain HTTP, each leaves half the path open.
- **Logging the sensitive payload.** The most-missed leak. Log identifiers, not sensitive values.
- **Hoarding data.** Collecting or retaining fields the app never uses enlarges every breach. Drop them.
- **A posture with no residual risk.** Claiming zero risk is a red flag; real postures state what remains so the owner can decide.
- **Encrypting data that should be hashed.** Passwords are hashed, not encrypted — revisit W6.1's decision table if unsure.
- **Writing a posture once and never updating it.** The posture must track the app; a field added next sprint that nobody adds to the map is an unprotected field. Revisit it whenever the data changes.

## Go deeper

Mature systems add **envelope encryption**: a key-management service holds a master key that never leaves it, and each piece of data is encrypted with a short-lived data key that is itself encrypted by the master key. This keeps the master key fully separate from the data and makes rotation cheap — you re-wrap data keys without re-encrypting terabytes. The principle is the same one you applied by hand here: the key that can read the data is never sitting next to the data.

Data minimisation is also a legal and ethical posture, not only a technical one: privacy regimes expect you to collect and keep only what you need, and "we never stored it" is the strongest possible answer to a data-subject request or a breach notice. Security and privacy point the same way here.

Residual risk is where engineering meets judgement. You will rarely drive risk to zero; the job is to reduce it to something the system's owner can knowingly accept, and to say what that is. A posture document that names the residual risk is what lets a non-engineer make that call responsibly — and it is the artifact a reviewer or auditor will ask for first.

**Envelope encryption in code.** Here is the pattern spelled out: a master key (which in production never leaves a KMS) encrypts a fresh per-record *data key*, and the data key encrypts the record. The wrapped data key is stored with the record; the master key is not:

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

master = AESGCM.generate_key(bit_length=256)        # lives only in the KMS
data_key = AESGCM.generate_key(bit_length=256)      # fresh per record
n1 = os.urandom(12)
wrapped = n1 + AESGCM(master).encrypt(n1, data_key, None)   # stored WITH the record
n2 = os.urandom(12)
row = n2 + AESGCM(data_key).encrypt(n2, b"sensitive row", None)

# to read: unwrap the data key with the master key, then decrypt the row
dk = AESGCM(master).decrypt(wrapped[:12], wrapped[12:], None)
print("unwrap + decrypt:", AESGCM(dk).decrypt(row[:12], row[12:], None).decode())
```

```text
unwrap + decrypt: sensitive row
```

Rotation is then cheap: to rotate the master key you re-wrap the small data keys, never the bulk data. And a database dump contains only wrapped keys and ciphertext — useless without the master key in the KMS.

**Verifying TLS from the outside.** To confirm transit protection is actually on, check the live endpoint rather than trusting config. `openssl` shows the negotiated protocol and certificate:

```bash
# confirm TLS is negotiated and inspect the certificate
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -dates
```

If a sensitive endpoint answers on plain HTTP, or the certificate is expired or wrong, that is a transit finding regardless of what the code says.

**Inspecting the stored row.** The fastest way to check at-rest protection is to look at what actually landed in storage. A stored record should be opaque — nonce plus ciphertext, no readable value and no key:

```python
print("stored bytes (hex):", row.hex()[:48], "...")
print("readable sensitive value present?", b"sensitive" in row)
```

```text
stored bytes (hex): a1b2...  ...
readable sensitive value present? False
```

If you can read the sensitive value in the dump, or find the key beside it, the at-rest protection is not done.

**Minimisation in code.** The strongest protection for a field is not to hold it. Where you must keep something, keep the least revealing form — store a card's last four digits, not the full number; store a hash of an identifier you only ever need to *compare*, not the identifier itself:

```python
import hashlib
full_card = "4111 1111 1111 4417"
stored = {"last4": full_card.replace(" ", "")[-4:]}   # keep only what the UI needs
# an opaque lookup key, when you only ever compare, never display:
stored["id_fingerprint"] = hashlib.sha256(b"national-id:12345").hexdigest()[:16]
print(stored)
```

```text
{'last4': '4417', 'id_fingerprint': 'a1c3...'}
```

Every field you reduce this way is a field that cannot leak in full, and it often removes a compliance obligation along with the risk — you cannot be asked to protect, disclose, or delete data you never stored. Make "do we actually need this field?" the first question of the project, not the last.

### Scenario: the breach that exposed almost nothing

Two companies lost a database backup the same month. The first stored everything in plaintext and had to notify every customer that names, phone numbers, and card data were exposed. The second had done this project's work: TLS everywhere, card data encrypted with keys held in a KMS separate from the data, minimal fields collected, and sensitive values kept out of logs. Their stolen backup was ciphertext with no keys — the posture document let them tell regulators, truthfully, that the encrypted data was not readable and that they had never stored the fields the first company lost. Same incident type, vastly different outcome. The difference was not luck; it was the five moves, done ahead of time, and written down.

## Check yourself

1. Why keep the encryption key separate from the data it protects? **Answer:** If the key is stored with (or hardcoded near) the data, a single breach exposes both and the encryption is useless; separation means a stolen dump is ciphertext with no key.
2. Why protect data both in transit and at rest? **Answer:** Data is exposed on the wire and in storage; protecting only one leaves the other path open.
3. How does data minimisation reduce breach impact? **Answer:** Data you never collect, log, or store cannot leak — holding less directly shrinks the blast radius.
4. What belongs in the stored row for an encrypted field? **Answer:** The nonce plus the ciphertext (and any associated data) — never the key.
5. Why does a good posture state a residual risk? **Answer:** Because controls rarely eliminate risk; naming what remains lets the system's owner knowingly accept or further mitigate it.

## Your variation

Add a data-minimisation note to your posture: name the sensitive data you stopped collecting or logging, and explain in a sentence or two why removing it reduces the impact of any future breach. Commit it with the project.

## Workplace note

Protecting sensitive data end to end — in transit, at rest, with keys and secrets handled properly, and as little data held as the app can manage — is the ultimate goal of application security, because breaches are ultimately about data. An engineer who can map an app's sensitive data, protect each item correctly on both paths, keep the keys where a dump cannot reach them, hold only what is needed, and write an honest posture with its residual risk is delivering exactly what a security review, an auditor, or an incident response will ask for. This project is the one you point to when someone asks whether you can actually protect the data that matters.
