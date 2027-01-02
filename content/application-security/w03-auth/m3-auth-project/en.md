---
id: m3-auth-project
lang: en
title: "Project: secure an app's authentication and sessions"
minutes: 150
outcomes:
  - "Secure a practice app's full identity flow: registration, login, sessions, logout, recovery."
  - "Apply correct standards throughout and verify each against its attack."
  - "Document the identity layer's security so a team can trust it."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make an app's identity layer solid

Secure the complete authentication and session layer of a practice app: correct password storage, brute-force defence, secure sessions, safe logout, and account recovery. The whole identity flow, fixed to standard, verified and documented. This is the layer attackers probe first, and this is your Week 3 proof.

## Before you begin

You work across the practice app's full identity flow — registration, login, session, logout, and password reset. You bring together Mission 1 (passwords, MFA, flow) and Mission 2 (sessions, cookies).

```console
$ grep -rnE "password|session|login|logout|reset|token" app.py | wc -l
$ # the identity layer is usually spread across several handlers — find all of them
```

The one idea to hold: **the identity layer resists takeover only if *every* stage is secured — a perfect login with a weak password-reset is still a takeover waiting to happen.** Attackers probe the whole flow and attack the weakest stage, and the weakest stage is very often **account recovery**, not login. This project is the discipline of securing registration, login, sessions, logout *and* recovery to standard, verifying each against the specific attack it must resist, and documenting it so the team can trust the layer as a whole. Done right, identity holds even when other parts of the app fail — which matters, because compromised identity is the fastest path to a breach.

## Concept

Secure the **whole flow**, stage by stage.

| Stage | What to get right | Attack it resists |
|---|---|---|
| Registration | slow salted hashing (bcrypt/argon2); no enumeration; password strength/breach check | weak-password and enumeration |
| Login | rate limit/lockout; generic constant-time response; MFA | brute force, credential stuffing, enumeration |
| Session | random ID; `HttpOnly; Secure; SameSite`; expiry; regenerate on login | theft, fixation, CSRF |
| Logout | server-side invalidation | stolen-session reuse |
| Recovery | secure single-use, expiring reset tokens; no security questions; no enumeration | account takeover via reset |

### Account recovery: the usual weak point

Password reset is where many takeovers happen, because teams harden login and forget the reset path that *bypasses* it. Get it right:

- Send a **single-use, time-limited, unguessable** reset token (a long random value), never a guessable link or a sequential id.
- Do not reveal whether an email is registered ("if that address exists, we have sent a link").
- Invalidate the token on use and on password change, and expire it quickly.
- **Never** use security questions (mother's maiden name is public) as a recovery factor.
- Regenerate sessions and consider requiring re-login/MFA after a reset.

### Verify against attacks, not just "it works"

For each stage, the test is adversarial: same password → different stored hashes; lockout triggers; unknown vs wrong-password responses indistinguishable; fixation attempt fails; logout invalidates server-side; a reset token cannot be reused or guessed.

## Watch it done

Hawa secures the practice app's identity layer end to end. Registration and login she brings to the Mission-1 standard (bcrypt, rate limit, generic response, MFA). Sessions she brings to the Mission-2 standard (random ID, flags, expiry, regeneration, real logout). Then she turns to recovery and finds the weak link: a reset link with a sequential numeric id and no expiry. "Perfect login, open back door," she says — she replaces it with a single-use, expiring, random token, a non-enumerating message, and invalidation on use. She documents each stage with the attack it now resists. "Attackers hit the weakest stage. The reset path is usually it, so it gets the same rigour as login."

## Lab: Week 3 proof

1. **Map** the app's full identity flow (registration, login, session, logout, recovery) and find every handler.
2. **Secure each stage** to standard (hashing + MFA + flow from M1; sessions from M2; recovery as above).
3. **Verify each** against its specific attack (adversarial tests, not just happy path).
4. **Document `identity-security.md`**: per stage, the control and the attack it resists, with evidence from your tests.
5. **Commit** the fixed code and the document. This is portfolio piece #5.

**Try it yourself:** attack your own reset flow before and after. Before: can you request a reset for an email and tell from the response whether it is registered? Can you guess or reuse a token? After the fix, confirm both fail. The reset path is the stage learners most often secure last and attackers exploit first — prove yours holds.

## Common mistakes

- Hardening login but leaving recovery weak — the reset path bypasses login, so a guessable/reusable reset token is a full takeover regardless of how strong login is.
- Security questions as a recovery factor — the answers are public or guessable; use emailed single-use tokens instead.
- Reset tokens that do not expire or can be reused — single-use and short-lived, invalidated on use and on password change.
- Enumeration anywhere in the flow (registration, login, *or* reset) — keep responses generic across all three.
- Documenting "it works" instead of "it resists X" — the deliverable is the control mapped to the attack, with evidence, so the team can trust the layer.

## Go deeper

The identity layer is the clearest place to see **defence in depth** as a system property rather than a slogan: strong hashing assumes the database will someday leak; MFA assumes a password will someday be guessed or phished; session flags assume XSS or a hostile network; reset-token rigour assumes the reset path will be probed. Each control is chosen because the layer before it *will* eventually fail. A reviewer reading your `identity-security.md` should see that assumption stated at every stage — that is what distinguishes a hardened layer from a merely working one.

This is also where security meets usability, and the trade-offs are real: aggressive lockout can become a denial-of-service on legitimate users; mandatory MFA has enrolment and recovery costs; short session timeouts annoy people. The professional move is not maximal security everywhere but *proportionate* security with the reasons documented — which is exactly the judgement GRC (the governance course) formalises and which a good identity document already shows.

**Think it through:** your login uses bcrypt, rate limiting and MFA, and your sessions have every flag — yet a pentester takes over an account in minutes. Where do they most likely go, and why does it matter for how you prioritise? *(Almost certainly the password-reset flow: if it enumerates accounts, issues guessable or non-expiring tokens, or does not require the second factor after reset, it bypasses everything you hardened on the login. It matters because it shows security is only as strong as the weakest stage of the flow — so effort should be distributed across the whole identity layer, with the often-neglected recovery path getting the same rigour as login, rather than piled onto the login you already trust.)*

## Check yourself

1. Why must the *whole* identity flow be secured, not just login?
2. Why is account recovery so often the weak point?
3. What makes a reset token secure?
4. Why avoid security questions for recovery?
5. What should the security document state for each stage?

**Answers.**
1. Because attackers probe the whole flow and attack the weakest stage; a perfect login with a weak reset (or logout, or session) is still a takeover — the layer is only as strong as its weakest stage.
2. Because teams harden login and forget that the reset path *bypasses* login entirely, so a guessable/reusable/non-expiring reset token grants takeover regardless of login strength.
3. Single-use, time-limited, unguessable (long random), invalidated on use and on password change, sent without revealing whether the account exists.
4. Because the answers are public or guessable (maiden name, first school), so they are a weak factor; an emailed single-use token is far stronger.
5. The control applied and the specific attack it resists, with evidence from an adversarial test — so the team can trust the layer, not just see that it works.

## Your variation

Attack your own reset flow and report the before/after: whether it enumerated accounts, whether a token could be guessed or reused, and prove both fail after your fix. State in one line why the reset path deserves the same rigour as login.

## Workplace note

Securing the complete identity layer — login *and* sessions *and* recovery — to standard, verifying each stage against its attack, and documenting control-versus-threat is exactly the deliverable a security engineer produces when a team asks "is our auth solid?" It is the layer attackers target first, so being trusted to harden it end to end, and to catch that the reset path is usually the real back door, is high-value competence in any organisation.
