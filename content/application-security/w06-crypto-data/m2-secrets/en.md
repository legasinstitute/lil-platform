---
id: m2-secrets
lang: en
title: "Secrets management in applications"
minutes: 120
outcomes:
  - "Keep secrets out of code."
  - "Manage application secrets safely."
  - "Handle keys and config securely."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Keep application secrets safe

A hardcoded secret is one of the most common and most damaging mistakes in our codebase, and it is entirely preventable. An API key in the source, a database password in a committed config file, a signing key pasted into a script "just to test" — each one is a credential that anyone who can read the code now holds. And because we use version control, a secret that was ever committed is exposed *even after you delete it*, because it lives on in history.

Your job is to learn to keep secrets — API keys, database passwords, signing keys — out of code and to handle them safely at runtime, then to fix a practice app that leaks them. This is the highest-leverage habit in the whole course: it is simple, it is mechanical, and it prevents a large share of real breaches.

## Before you begin

You need Python 3 and `git`. You should be able to read an environment variable in code and run a few `git` commands. Set a throwaway variable so the runtime-injection examples work:

```bash
export API_KEY="FAKEKEY123"     # a throwaway placeholder, never a real key
python3 -c "import os; print('loaded:', os.environ['API_KEY'][:7] + '...')"
```

This lesson connects directly to two things you already know. It applies the DevOps secrets practices at the application level, and it mirrors this platform's own repository rule: **never write secrets, tokens, passwords or real data into any file; use a placeholder such as `CHANGE_ME` and keep the real value in a secret store.** You are about to see exactly why that rule exists.

## Concept

Application secrets — API keys, database credentials, signing keys, encryption keys — must **never live in source code or be committed to version control**. Instead they are **injected at runtime**, from the environment or a secrets manager, and read by the app when it starts. Four principles govern how you handle them.

**Out of code.** No secret in a source file, a committed config, a Dockerfile, or a CI script. The code references a name (`API_KEY`); the value arrives at runtime.

**Out of logs and errors.** A secret printed into a log line or an exception message has leaked just as surely as one in the source — logs get shipped to third-party services, screenshots, and support tickets. Scrub them.

**Least privilege.** A secret should grant only what the app needs: a read-only database user, an API key scoped to one function, a token that cannot create more tokens. Then a leak is a smaller fire.

**Rotation.** Secrets are rotated on a schedule, and *immediately* if exposed. The crucial point: removing a leaked secret from the latest code does **not** un-expose it, because it remains in version-control history (and in anyone's clone, and in backups). The only fix for an exposed secret is to rotate it — revoke the old value and issue a new one.

Finally, you **scan** for secrets so that the ones that slip through are caught before — or just after — they are committed.

It helps to understand *why* this one mistake is so costly compared to other bugs. Most bugs are local: they affect one feature, one request, one user, and a fix in the latest code resolves them. A leaked secret is different on two axes. First, it is not local — one database password can open every record, one cloud key can run up a bill or delete everything, one signing key can forge any token. Second, it is not fixed by a code change, because the exposure already happened the moment the secret was committed, pushed, logged, or shown. That combination — high blast radius and no take-backs — is what moves secrets management from "good practice" to "the first thing to check." It is also why this platform's own repository rule is absolute: no secret in any file, ever, placeholder only. The rule is not bureaucracy; it is the one control that stops an entire category of breach at the cheapest possible point, before the secret exists in a place it can leak from.

| Where a secret must NOT be | Where it SHOULD be                    | Why                                       |
|----------------------------|---------------------------------------|-------------------------------------------|
| Source code                | Environment variable / secrets manager| Code is read by many; history is forever  |
| Committed config file      | `.env` (git-ignored) or a vault       | A committed file is in history forever    |
| Logs and error messages    | Never logged; redacted                | Logs leave the system and get shared       |
| Dockerfile / CI script     | Injected CI secret / runtime env      | Images and pipelines are widely readable   |
| A broad, long-lived token  | A scoped, rotatable credential        | Least privilege limits the blast radius    |

Different secrets call for different handling — an API key you can revoke in seconds is a very different risk from a TLS private key whose rotation means reissuing a certificate. Knowing which kind you are holding tells you how urgent a leak is and how long the cleanup will take. The table below is a quick guide to the kinds you will meet in an application and what each needs.

| Secret type         | Typical home              | Rotation trigger            | Extra care                         |
|---------------------|---------------------------|-----------------------------|------------------------------------|
| API key (3rd party) | Secrets manager / env     | On exposure; periodically   | Scope to least privilege           |
| Database password   | Secrets manager / env     | On exposure; periodically   | Use a scoped DB user, not admin    |
| Signing / JWT key   | Secrets manager           | On exposure; scheduled      | Separate key per environment       |
| Encryption key      | KMS / secrets manager     | On exposure; scheduled      | Never stored with the data         |
| OAuth client secret | Secrets manager           | On exposure                 | Never shipped to a browser/client  |
| TLS private key     | Host / secret store       | On exposure; on cert renew  | File permissions locked down       |

## Watch it done

Hawa opens a service and finds an API key hardcoded in the source and a database password in a committed config. She fixes the code first, moving both to environment-injected values:

```python
# BEFORE — secret in the source (placeholders shown; a real key would be here)
API_KEY = "FAKEKEY123"
DB_PASS = "FAKEPW"
```

```python
# AFTER — injected at runtime, never in the file
import os
API_KEY = os.environ["API_KEY"]   # set in the environment / secrets manager
DB_PASS = os.environ["DB_PASS"]
```

"The code now names the secret instead of containing it," she says. "At runtime the value comes from the environment. In the repo I leave a `.env.example` with `API_KEY=CHANGE_ME` so a teammate knows what to set, and `.env` itself is git-ignored."

Then she makes the point that surprises people. She has removed the key from the latest file — but it was committed once, so she checks whether it is really gone:

```bash
# The latest file is clean...
cat config.py
```

```text
import os
API_KEY = os.environ["API_KEY"]
DB_PASS = os.environ["DB_PASS"]
```

```bash
# ...but git history still holds the original value:
git log -p -- config.py | grep "FAKEKEY123"
```

```text
-API_KEY = "FAKEKEY123"
+API_KEY = "FAKEKEY123"
```

"There it is — in history, in two places. Anyone who has ever cloned this repo has that key on their disk right now. `git grep` across every commit finds it too":

```bash
git rev-list --all | while read c; do git grep -n "FAKEKEY123" "$c"; done
```

```text
17ea3d4...:config.py:1:API_KEY = "FAKEKEY123"
```

"So removing it from the latest commit is **not** enough. This key is burned. I rotate it: revoke the exposed value at the provider and issue a new one, which goes straight into the secrets manager and never touches the code. Scrubbing history with `git filter-repo` is worth doing too, but rotation is the fix that actually protects us — you must assume the old value is already copied."

Finally she adds a scan so this is caught automatically, using a small pattern for the key shapes the team uses:

```bash
# pre-commit / CI secret scan (simplified pattern)
grep -nE '(API_KEY|SECRET|PASSWORD|DB_PASS|TOKEN)\s*=\s*"[^"]+"' scanme.txt
```

```text
1:API_KEY = "FAKEKEY123"
2:DB_PASS = "FAKEPW"
```

"This simple pattern flags secret-looking assignments. In production we run a proper scanner like `gitleaks` or `detect-secrets`, which also carries rules for known provider key shapes — a Stripe live key (the `sk_live` prefix), a GitHub token (the `ghp` prefix), an AWS key (`AKIA…`) — as a pre-commit hook and in CI, so a secret is blocked before it is ever committed. A secret in the code is a secret the whole world may have — out of code, injected at runtime, least privilege, rotated if exposed."

## Lab

You will fix a practice app that leaks secrets.

1. **Find the leaks.** Search the app for hardcoded or committed secrets — keys, passwords, tokens in source, config, Dockerfiles, CI scripts — and for any secret printed into logs or error messages.
2. **Move them out.** Replace each with a runtime-injected value read from the environment or a secrets manager. Add a `.env.example` using `CHANGE_ME` placeholders and git-ignore the real `.env`.
3. **Scrub logs.** Remove any code path that logs a secret; redact it if the line must stay.
4. **Least privilege and rotation.** For each exposed secret, note that it must be rotated (revoke and reissue) because committing it exposed it, and check each credential is scoped as narrowly as the app allows.
5. **Add scanning.** Add a secret-scanning step (a pattern grep at minimum, ideally `gitleaks`/`detect-secrets`) and show it running.
6. **Verify and commit.** Show that no secret remains in the current code or logs, and commit. In your note, explain why removing a secret from the latest code is not enough and what you did instead.

**Try it yourself:** in a throwaway repo, commit a fake key, then remove it in a second commit, then run the two history commands from *Watch it done*. Seeing the "deleted" key reappear from history is the lesson; you will never treat a leaked secret as gone again.

## Common mistakes

- **Deleting a leaked secret and calling it fixed.** History keeps it. Rotate the value — that is the only real remedy.
- **Committing the `.env` file.** Commit `.env.example` with placeholders; git-ignore the real one.
- **Secrets in the Dockerfile or CI YAML.** These are as readable as source. Use the CI's own secret store and inject at runtime.
- **Logging secrets.** A token in a debug log leaves the system the moment logs are shipped. Redact before logging.
- **One giant admin key everywhere.** A broad, long-lived credential turns any leak into a full compromise. Scope it down.
- **No scanning.** Without a pre-commit/CI scan, the next secret leaks the same way. Automate the catch so it does not depend on anyone remembering.
- **Assuming internal means safe.** A secret committed to a private repo is still exposed to everyone with access, every fork, and every backup of that repo. Treat private as "many people," not "no one."

## Go deeper

A **secrets manager** (HashiCorp Vault, AWS Secrets Manager, cloud KMS-backed stores) goes beyond environment variables: it can issue short-lived, dynamically-generated credentials, enforce access policies, and log every read. For an application, the pattern is the same as the env-var version — the code asks for a secret by name at runtime — but the store adds rotation, auditing, and least privilege as first-class features.

Purging a secret from history with `git filter-repo` (or the older BFG) rewrites every commit and forces everyone to re-clone; do it to reduce lingering exposure, but never as a substitute for rotation, because you cannot recall the copies that already left. Treat "it was committed" as "it is public."

Scanning has two layers worth running together: a **pre-commit hook** that blocks a secret before it enters history, and a **CI scan** that catches anything that got past the hook (including on machines without the hook installed). Tools like `gitleaks` and `detect-secrets` maintain rule sets for common key shapes so you are not hand-writing every pattern.

**Loading secrets at runtime.** In development, a git-ignored `.env` file plus a loader keeps secrets out of the source while staying convenient. In production the same code reads from the real environment or a secrets manager — the app does not know or care which:

```python
import os
# python-dotenv loads a git-ignored .env in dev; in prod the vars are already set
try:
    from dotenv import load_dotenv; load_dotenv()
except ImportError:
    pass
API_KEY = os.environ["API_KEY"]        # raises loudly if missing — fail fast, don't default
```

Never write a fallback like `os.environ.get("API_KEY", "sk_live_...")` — a hardcoded default is a hardcoded secret. Fail fast instead, so a missing secret stops the app rather than quietly using a baked-in value.

**Redacting secrets from logs.** If a value *might* reach a log line, redact it at the boundary rather than trusting every call site:

```python
import re
SECRET_RE = re.compile(r'(API_KEY|DB_PASS|SECRET|TOKEN)\s*=\s*"[^"]+"')
def redact(msg: str) -> str:
    return SECRET_RE.sub(r'\1 = "[REDACTED]"', msg)

print(redact('charge failed: API_KEY = "FAKEKEY123"'))
```

```text
charge failed: API_KEY = "[REDACTED]"
```

Production scanners and redactors also match provider key shapes (the `sk_live`, `ghp`, and `AKIA…` prefixes above); the assignment pattern here keeps the example self-contained.

A redaction filter on your logger is a cheap backstop: even if a secret slips into a log call, it never lands in the log file or the third-party log service. Treat it as defence in depth, not a primary control — the primary control is still never putting the secret into the log call in the first place. The filter exists for the mistake you did not catch, and for the third-party library that logs more than you expected.

One more habit worth building: when you add a new secret, decide its rotation story *before* you ship it. Who can rotate it, how long it takes, and what breaks during the swap are questions you never want to answer for the first time during an incident. A secret whose rotation is a documented, practised step is a secret you can revoke the moment it leaks; a secret nobody knows how to rotate becomes the reason a breach drags on for days.

### Scenario: the key that lived on in a fork

An engineer committed a cloud access key, noticed within the hour, deleted it in the next commit, and moved on — the latest code was clean, so it felt fixed. Weeks later the key was used to spin up servers for crypto-mining. What happened: in that hour, CI had run, a teammate had pulled, and the repo had been forked internally — the key was copied to half a dozen places, and deleting it from `main` reached none of them. The only thing that would have helped was rotation in that first hour: revoke the key so the copies are worthless. This is the whole lesson in one incident — *removal is not rotation*, and a committed secret must be treated as public the instant it lands.

## Check yourself

1. You find an API key committed last month and delete it today. Is the app safe? **Answer:** No — the key is still in history and in clones. You must rotate it (revoke and reissue).
2. Where should an application secret come from at runtime? **Answer:** The environment or a secrets manager — never from source or committed config.
3. Why git-ignore `.env` but commit `.env.example`? **Answer:** The example documents which variables to set using `CHANGE_ME` placeholders, with no real values; the real `.env` must never be committed.
4. Why does least privilege matter for a secret? **Answer:** It limits the damage if the secret leaks — a narrowly scoped, rotatable credential causes far less harm.
5. Why scan in CI as well as a pre-commit hook? **Answer:** The hook can be missing on a contributor's machine; the CI scan is the backstop that runs for everyone.

## Your variation

Explain, in your own words and with a concrete example, why removing a secret from the latest code is not enough if it was ever committed — and exactly what you must do instead. Commit it with your fix.

## Workplace note

Keeping secrets out of code and handling them safely is among the highest-leverage security practices there is: leaked credentials are behind a large share of real breaches, and the fix is cheap and mechanical. The habit you build here — name the secret, inject it at runtime, scope it, scan for it, and rotate it the instant it is exposed — protects every app you will ever build, and it is exactly the rule this platform's own repository enforces. Engineers who internalise "it was committed, so it is public" stop an entire class of incidents before they start.
