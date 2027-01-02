---
id: m2-sessions
lang: en
title: "Sessions and tokens done right"
minutes: 150
outcomes:
  - "Manage sessions securely: random IDs, correct cookie flags, expiry, regeneration."
  - "Handle tokens (incl. JWTs) safely and know where they are stored and validated."
  - "Defend the common session attacks: theft, fixation, CSRF."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Keep users logged in, safely

After login, the app must remember who the user is — and that memory is a target. Learn secure session management: how to issue, store and expire session identifiers or tokens safely, which cookie flags defend which attack, and how to defeat session fixation and CSRF. Fix a practice app's session handling and explain the attack each control defends.

## Before you begin

You work in the practice app's session/cookie handling. The flags below are HTTP standards; every framework exposes them.

```console
$ curl -sI https://localhost:3000/login -c - | grep -i set-cookie
Set-Cookie: session=...; HttpOnly; Secure; SameSite=Lax; Path=/
```

The one idea to hold: **after login, a session ID or token *is* the user's identity to your app — so stealing or forging it is impersonation, and every control exists to stop that.** A session ID must be random enough that nobody can guess it, carried in a cookie flagged so JavaScript cannot read it (`HttpOnly`, defeating theft via XSS), sent only over HTTPS (`Secure`), and not attached to cross-site requests (`SameSite`, defeating CSRF). It must **expire**, **invalidate on logout**, and be **regenerated at login** (defeating fixation). Each flag and each rule maps to a specific attack; knowing the mapping is what lets you reason about a session scheme instead of cargo-culting flags.

## Concept

After authentication, a **session** identifies the user on each request — either a server-side session keyed by a cookie-stored **session ID**, or a self-contained **token** such as a JWT.

### Session IDs and cookie flags

The session ID must be **random and unguessable** (from a cryptographically secure generator, long enough that brute force is hopeless) — never sequential, never derived from the username. Then the cookie carrying it is flagged:

| Flag | What it does | Attack it defends |
|---|---|---|
| `HttpOnly` | cookie not readable by JavaScript | session theft via XSS |
| `Secure` | cookie sent only over HTTPS | theft by network sniffing |
| `SameSite=Lax/Strict` | cookie not sent on cross-site requests | CSRF |
| `Path` / short `Max-Age` | scope and lifetime | limits exposure window |

### Lifecycle rules

- **Expire** sessions (idle and absolute timeouts) — a session that lives forever is a credential that never expires.
- **Invalidate on logout** server-side — deleting the cookie is not enough; the server must forget the session, or a stolen copy still works.
- **Regenerate the session ID at login** — issue a fresh ID after authenticating, so an attacker who planted a known ID before login (session **fixation**) cannot ride it afterward.

### Tokens (JWTs)

A JWT carries its claims in the token itself, signed by the server. The security questions are: **where is it stored** (an `HttpOnly` cookie is safer than `localStorage`, which XSS can read), **how is it validated** (verify the signature and the algorithm — reject `alg: none` and algorithm-confusion tricks), and **how is it revoked** (self-contained tokens are hard to revoke before expiry, so keep lifetimes short and use refresh tokens). "Stateless" is a benefit and a cost: nothing to look up, but nothing to invalidate.

## Watch it done

Hawa inspects the practice app's cookies: the session ID is a short incrementing number with no flags. "Guessable, readable by any XSS, sent on every cross-site request — three attacks in one cookie." She switches to a long random ID, sets `HttpOnly; Secure; SameSite=Lax`, adds a 30-minute idle and 12-hour absolute expiry, makes logout delete the server-side session, and regenerates the ID on login. She tests fixation — planting an ID before login no longer works, because login issues a new one — and shows that a stored XSS payload can no longer read the cookie. "Each change closed a named attack; none of it is decoration."

## Lab

1. **Inspect** the practice app's session handling: ID generation, cookie flags, expiry, logout, login.
2. **Fix** it: random unguessable IDs; `HttpOnly; Secure; SameSite`; idle + absolute expiry; real server-side logout; session regeneration on login.
3. If it uses tokens, **review** storage (prefer `HttpOnly` cookie), validation (verify signature and algorithm), and lifetime.
4. **Verify** each (fixation attempt fails after the regeneration fix; cookie unreadable by JS; logout invalidates server-side) and commit, noting the attack each control defends.

**Try it yourself:** for each of the three cookie flags, write the one-sentence attack it stops, then remove that flag in your app and describe what becomes possible. If you cannot name the attack a flag defends, you are setting it by superstition, not understanding — and you will not know when it is safe to relax it.

## Common mistakes

- Guessable or sequential session IDs — an attacker enumerates valid sessions; IDs must be long and cryptographically random.
- Setting cookie flags by habit without knowing what each defends — you cannot reason about exceptions (e.g. `SameSite=None` for a legitimate cross-site case) safely if you do not know the attack.
- Logout that only clears the client cookie — the server must invalidate the session, or a stolen copy keeps working.
- Not regenerating the session ID at login — leaves session fixation open.
- Storing JWTs in `localStorage` then relying on them for auth — XSS can read them; prefer an `HttpOnly` cookie, and never trust a token without verifying its signature and algorithm.

## Go deeper

CSRF and XSS are a revealing pair here. `HttpOnly` defends the cookie against *theft* by XSS, and `SameSite` defends against *CSRF* (a malicious site making the browser send your cookie). But note `HttpOnly` does **not** stop XSS from simply *making requests* as the user from within the page — which is why XSS is so dangerous and why output encoding (Week 5) matters even with perfect cookies. Controls compose; none is a silver bullet, and knowing what each does *not* cover is as important as what it does.

The stateless-token trade-off recurs across modern apps. JWTs scale beautifully (no session store to consult) but revocation is genuinely hard — a compromised token is valid until it expires. The usual resolution is short-lived access tokens plus a revocable refresh token, which buys most of the scalability while keeping a kill switch. When you choose sessions vs tokens, you are choosing where the "forget this user now" button lives.

**Think it through:** your app sets `HttpOnly; Secure; SameSite=Strict` on the session cookie, yet a stored-XSS bug still lets an attacker perform actions as the logged-in victim. How, if the cookie cannot be read? *(The attacker's JavaScript runs in the victim's page, so it does not need to read the cookie — it just makes same-origin requests (fetch/XHR), and the browser attaches the `HttpOnly` cookie automatically. `HttpOnly` stops the cookie being exfiltrated, and `SameSite` stops cross-site forgery, but neither stops script already running on your origin from acting as the user. That is why XSS is critical regardless of cookie flags, and why the real fix is to prevent the XSS (output encoding, Week 5) — session flags are necessary, not sufficient.)*

## Check yourself

1. Why must a session ID be random and unguessable?
2. Which attack does each of `HttpOnly`, `Secure`, `SameSite` defend?
3. Why is clearing the client cookie insufficient for logout?
4. What is session fixation and which control defeats it?
5. Why can `HttpOnly` cookies still be abused by XSS, and what does that imply?

**Answers.**
1. Because the session ID is the user's identity to the app; a guessable or sequential ID lets an attacker enumerate or predict valid sessions and impersonate users.
2. `HttpOnly` — session theft via XSS (JS cannot read the cookie); `Secure` — theft by network sniffing (HTTPS only); `SameSite` — CSRF (cookie not sent on cross-site requests).
3. Because the server-side session still exists, so a stolen copy of the session ID keeps working; logout must invalidate the session on the server.
4. An attacker fixes a known session ID before the victim logs in; regenerating the session ID at login defeats it by issuing a fresh ID the attacker does not know.
5. Because XSS runs in the user's page and can make authenticated same-origin requests (the browser attaches the cookie automatically) without reading it; so XSS must be prevented at its source — cookie flags are necessary but not sufficient.

## Your variation

For each of `HttpOnly`, `Secure`, `SameSite`, write the one-sentence attack it stops and what becomes possible if you omit it — and note one legitimate case where you might set `SameSite=None`, and what you must then do to stay safe.

## Workplace note

Secure session handling is where many real account-takeovers actually happen, long after the login itself is solid — a guessable ID, a missing flag, a logout that does not invalidate. Being able to map each control to the attack it defends is what lets you review a session scheme with judgement, justify every flag, and know precisely what each layer does and does not cover.
