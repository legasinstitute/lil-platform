---
id: m3-client-project
lang: en
title: "Project: harden an app's client-side security"
minutes: 150
outcomes:
  - "Fix XSS everywhere with consistent context-aware encoding and correct framework use."
  - "Fix CSRF on all state-changing actions (tokens + SameSite)."
  - "Apply a strong, central set of security headers and verify the client-side posture."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Harden the browser-facing surface

Harden the whole client-facing surface of a practice app: fix XSS everywhere (consistent encoding, framework protections used correctly), fix CSRF on every state-changing action (tokens + SameSite), and apply a strong set of security headers as defence in depth. Verify the protections hold and document the posture. This is where users are attacked directly — and this is your Week 5 proof.

## Before you begin

You work across the app's templates, client-side JS, state-changing endpoints, and response headers. You bring together Mission 1 (XSS/encoding/CSP) and Mission 2 (CSRF/headers).

```console
$ # the client-side surface = everything the browser renders, runs, or sends on the user's behalf
$ curl -sI https://localhost:3000/ | grep -iE "content-security|strict-transport|x-content|frame|referrer"
```

The one idea to hold: **the browser-facing surface is hardened only when XSS, CSRF and the header baseline are all fixed consistently and centrally — scattered patches leave the one gap the attacker uses.** Missions 1 and 2 gave the controls; this project is doing them *completely and once*: every output encoded (no stray `| safe`/`innerHTML`), every state-changing action token-protected, and one central middleware setting the security headers on every response. Then you prove it — XSS payloads render as text, forged requests are rejected, headers present — and document the posture so the team can trust the surface where users are directly attacked.

## Concept

The hardening has three consistent sweeps plus verification.

### 1. XSS — everywhere, by context

Grep for the danger spots and fix each; prefer framework auto-escaping, sanitise any genuine raw HTML:

```bash
grep -rnE "\| ?safe|innerHTML|document.write|render_template_string|dangerouslySetInnerHTML" .
```

### 2. CSRF — every state-changing action

Every POST/PUT/DELETE carries and checks an anti-CSRF token; session cookie is `SameSite`. One missed action is the CSRF.

### 3. Security headers — central, on every response

Set them once in middleware so no route is missed:

```python
@app.after_request
def secure_headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'"
    resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["X-Frame-Options"] = "DENY"
    return resp
```

### 4. Verify and document

Per control: the attack attempted and the proof it fails now.

```text
XSS-01 profile name stored XSS  -> renders as &lt;script&gt; text; CSP blocks inline  ✓
CSRF-01 change-email forgery     -> 403 without token; SameSite set                   ✓
HDR     headers present on all routes (middleware)                                    ✓
```

## Watch it done

Hawa hardens the practice app's client surface in three sweeps. XSS: she greps for `| safe` and `innerHTML`, removes the unjustified ones, sanitises the one genuine rich-text field, and confirms payloads render as text. CSRF: she adds tokens to every state-changing form and checks them, sets `SameSite=Lax`, and her forgery page gets a 403. Headers: she adds one `after_request` middleware so CSP, HSTS, `nosniff`, framing and referrer headers are on *every* response, not the handful she remembered. She documents each with its attempted attack and the proof it now fails. "Scattered fixes leave the one gap; central and consistent is what makes the surface trustworthy."

## Lab: Week 5 proof

1. **Fix XSS everywhere**: grep the danger spots, use auto-escaping, sanitise any real raw-HTML need; add a CSP.
2. **Fix CSRF on all state-changing actions**: tokens + `SameSite`.
3. **Apply security headers centrally** (one middleware, every response): CSP, HSTS, `nosniff`, framing protection, `Referrer-Policy`; fix open redirects/CORS.
4. **Verify and document `client-security.md`**: each control, the attack attempted, the proof it now fails.
5. **Commit** the fixes and the document. This is portfolio piece #7.

**Try it yourself:** after the header middleware is in, add a brand-new route and, without touching it further, confirm the security headers are already present on its response. If they are, your headers are central (every future route is covered); if you had to add them per route, a future route will ship without them — fix that, because the value is in making the safe headers automatic.

## Common mistakes

- Fixing XSS on the pages you remember, not via a grep of all danger spots — one unescaped field is stored XSS for everyone who views it.
- Token-protecting some state-changing actions but not all — the unprotected one is the CSRF.
- Setting security headers per route — you will miss some; set them centrally so every response (and every future route) is covered.
- A CSP with `'unsafe-inline'` — it allows exactly the injected inline scripts it was meant to stop; refactor inline scripts out and use `'self'`/nonces.
- Documenting "added headers" without proof — the deliverable is the attack attempted and the evidence it now fails.

## Go deeper

Client-side hardening is where "consistent and central" beats "comprehensive but scattered" most visibly, because the surface is large (every template, every JS file, every response) and the attacker needs only one gap. Central enforcement — auto-escaping on by default, one CSRF mechanism wrapping all state-changing routes, one header middleware — converts "did we remember everywhere?" into "is it on by default?", which you can then assert with a test (every response has the headers; every state-changing route rejects a missing token). That is the same make-the-safe-path-the-only-path principle you applied to injection and access control.

A strict CSP is the highest-leverage single control here and the most work: done properly (no `unsafe-inline`, scripts from `'self'` or with nonces/hashes) it neutralises most injected scripts even if an encoding is missed, but it requires moving inline scripts/styles out of your HTML. Teams roll it out in `Content-Security-Policy-Report-Only` first, collect what it *would* have blocked, fix the legitimate cases, then enforce. That staged rollout is the professional pattern for any powerful control that can break functionality.

**Think it through:** your client-security document says "added CSP, HSTS, CSRF tokens, fixed XSS." A reviewer asks "how do you know a new feature next month will still be protected?" What should already be true? *(The controls should be central and default, not per-feature: auto-escaping on by default, a CSRF mechanism that wraps all state-changing routes, and a header middleware that runs on every response — plus ideally tests asserting every response carries the headers and every state-changing route rejects a missing token. Then a new feature inherits the protections automatically and a regression (a `| safe`, a missing token) fails the build. "We fixed the current issues" is a point in time; "the protections are default and tested" is what keeps the surface hard as the app grows.)*

## Check yourself

1. Why harden the client surface centrally rather than per page/route?
2. What are the three sweeps that harden the client surface?
3. Why is `'unsafe-inline'` self-defeating in a CSP?
4. Why document the attack attempted, not just the control added?
5. How do you know a future route will be protected?

**Answers.**
1. Because the surface is large and the attacker needs one gap; central/default enforcement (auto-escape, one CSRF mechanism, one header middleware) covers every route including future ones, where scattered fixes miss.
2. XSS everywhere (context-aware encoding + CSP), CSRF on all state-changing actions (tokens + SameSite), and a central security-header baseline — plus verification.
3. Because it permits inline scripts, which is exactly what injected XSS is; the CSP then blocks nothing of the attack it was meant to stop.
4. Because the deliverable is proof the control works — the payload now renders as text, the forgery is rejected — not merely that a header or token was added.
5. If the controls are central/default (auto-escape, wrapping CSRF, header middleware) and backed by tests, a new route inherits them automatically and a regression fails the build.

## Your variation

After adding the header middleware, add a new route and confirm the security headers are already on its response without extra work. Explain in one line why central/default controls protect future features while per-route fixes do not.

## Workplace note

Hardening the client-facing surface — XSS, CSRF, and the header baseline, done consistently and centrally — protects users where they are attacked most directly, and the posture document (control, attack attempted, proof) is exactly what a security engineer hands a team and an auditor. Making the protections default and testable, so the next feature is safe by construction, is what turns a one-time hardening into a surface that stays hard.
