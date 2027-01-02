---
id: m2-csrf
lang: en
title: "CSRF and other client-side protections"
minutes: 150
outcomes:
  - "Explain CSRF and why automatic cookie-sending enables it."
  - "Defend state-changing requests with anti-CSRF tokens and SameSite cookies."
  - "Apply protective security headers and handle redirects and CORS safely."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop other sites acting as your users

A malicious page can make a victim's browser send an authenticated request to your app — changing their password, transferring funds — because browsers attach cookies automatically. That is CSRF. Learn the defences (anti-CSRF tokens and SameSite cookies), and while you are at the browser boundary, add the protective security headers and handle redirects and CORS safely. Fix CSRF in a practice app and know what each control defends.

## Before you begin

You work in the app's state-changing endpoints (POST/PUT/DELETE) and its response headers.

```console
$ # the attack is a page on evil.example that auto-submits a form to YOUR app:
$ # <form action="https://kfl.example/change-password" method="POST"> ... </form> + auto-submit
$ # the victim's browser attaches their KFL session cookie -> the app obeys
```

The one idea to hold: **CSRF works because the browser sends your cookie on any request to your site, even one triggered by another site — so the defence is to require, on every state-changing request, a proof the other site cannot supply.** Authentication does not help (the session is valid); the problem is the *request did not come from your app*. The two defences make the request unforgeable cross-site: an **anti-CSRF token** (a per-session secret your pages include and a foreign page cannot know) and **SameSite cookies** (the browser refuses to send the cookie on cross-site requests). Add the protective headers and careful redirect/CORS handling and the browser-facing surface stops trusting requests just because the cookie rode along.

## Concept

**CSRF** (cross-site request forgery) abuses automatic cookie-sending: a page the victim visits makes their browser issue an authenticated request to your app, and the app, seeing a valid session, obeys. It targets **state-changing** actions (change password/email, transfer, delete).

### Defence 1: anti-CSRF tokens

Issue a secret, per-session (or per-request) token, embed it in your forms/requests, and require it on every state-changing request. A foreign page cannot read it (same-origin policy), so it cannot forge a valid request:

```html
<form method="POST" action="/change-password">
  <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
  ...
</form>
```

```python
if request.form.get("csrf_token") != session["csrf_token"]:
    abort(403)      # reject: no valid token -> not from our app
```

### Defence 2: SameSite cookies

From Week 3: `SameSite=Lax` (or `Strict`) tells the browser not to send the session cookie on cross-site requests, which blocks the classic CSRF form post. It is a strong default and a good second layer, but tokens remain the primary, explicit defence (SameSite has edge cases and older-browser gaps).

### Other client-side protections

| Header | Defends |
|---|---|
| `Content-Security-Policy` | XSS (W5 m1), data injection |
| `Strict-Transport-Security` (HSTS) | forces HTTPS, defeats SSL-strip |
| `X-Content-Type-Options: nosniff` | MIME-sniffing attacks |
| `X-Frame-Options` / CSP `frame-ancestors` | clickjacking (framing your app) |
| `Referrer-Policy` | leaking URLs/tokens in the Referer header |

**Open redirects:** never redirect to a URL taken raw from input (`?next=...`) — validate it is a local path or an allow-listed host, or attackers use your domain to send victims to phishing sites. **CORS:** do not reflect arbitrary `Origin` into `Access-Control-Allow-Origin` with credentials; allow-list the origins you mean to trust.

## Watch it done

Hawa builds the attack on a scratch page: a hidden form that auto-POSTs to the practice app's `/change-email`. Logged in as the victim in another tab, visiting her page silently changes their email — CSRF, no XSS needed. She adds an anti-CSRF token to every state-changing form and rejects requests without it; her attack page now gets a 403 because it cannot read the token. She sets `SameSite=Lax` as the second layer, then adds HSTS, `nosniff`, `frame-ancestors 'none'`, and fixes an open redirect that took `?next=` unchecked. "Authentication was never the problem — the cookie was valid. The token is the proof the request came from *us*."

## Lab

1. **Demonstrate CSRF** on a state-changing endpoint of the practice app (a scratch page that forges the request).
2. **Fix it** with anti-CSRF tokens on all state-changing requests, and set `SameSite` on the session cookie.
3. **Add protective headers** (CSP, HSTS, `nosniff`, framing protection, `Referrer-Policy`) and fix any **open redirect** and over-permissive **CORS**.
4. **Verify** (the forged request is now rejected; headers present; redirect only to allowed targets) and commit, noting what each control defends.

**Try it yourself:** after adding the CSRF token, try your attack page again and confirm the 403. Then temporarily set the cookie to `SameSite=None` (but keep the token) and confirm the attack *still* fails — proving the token, not only SameSite, is doing the work. A defence you can remove without the attack succeeding was not the one protecting you.

## Common mistakes

- Relying on SameSite alone. It has edge cases, cross-site legitimate flows, and older-client gaps; use explicit anti-CSRF tokens as the primary defence with SameSite as a second layer.
- Protecting only some state-changing endpoints. Every POST/PUT/DELETE that changes state needs the token; one unprotected action is the CSRF.
- Putting the token somewhere a foreign page can read (e.g. a predictable value, or exposing it via a permissive CORS endpoint). The token's safety rests on same-origin — do not leak it.
- Open redirects from `?next=`. Validate against local paths/allow-listed hosts; an unchecked redirect turns your trusted domain into a phishing springboard.
- Reflecting `Origin` into `Access-Control-Allow-Origin` with credentials. That disables CORS protection; allow-list the specific origins you trust.

## Go deeper

CSRF and XSS interact in an important way: if you have XSS, you effectively have CSRF too, because the attacker's script runs *on your origin* and can read the anti-CSRF token and make same-origin requests. That is another reason XSS is so severe, and why CSRF tokens are necessary but not a substitute for fixing XSS — the layered model again. Conversely, an app that is a pure API consumed by its own SPA with tokens in headers (not cookies) has a different CSRF profile, because CSRF specifically exploits *automatic cookie* sending; header-based auth requests are not auto-attached cross-site. Knowing *why* CSRF works lets you reason about which of your flows are even exposed.

The security headers are small, high-leverage, and commonly missing — which is why a scanner will flag them. Treat them as a baseline you apply once, centrally, to every response (a middleware), not per route: HSTS to force HTTPS, `nosniff` and framing protection to stop a class of browser tricks, a real CSP for XSS. They are cheap defence-in-depth, but, as with CSP, some (framing, CSP) need testing so you do not break legitimate embedding or scripts.

**Think it through:** your app is a single-page app that authenticates with a bearer token sent in an `Authorization` header (not a cookie). A colleague insists you still need CSRF tokens on every request. Are they right? *(Largely no, for the classic CSRF vector: CSRF exploits the browser auto-attaching *cookies* to cross-site requests, and a bearer token in a custom header is not auto-attached by the browser to a forged cross-site request — the attacker's page cannot read or set your `Authorization` header due to same-origin rules. So header-based auth is structurally resistant to classic CSRF. The caveats: if any auth falls back to cookies, or state-changing actions accept cookie auth, CSRF is back; and you still need CORS configured correctly. The lesson is to reason from *why* CSRF works — auto-sent cookies — rather than applying the token reflexively where the vector does not exist.)*

## Check yourself

1. Why does CSRF work even though the user is authenticated?
2. How does an anti-CSRF token stop a forged request?
3. Why keep anti-CSRF tokens even with `SameSite` cookies set?
4. Why is an open redirect a security problem?
5. When is classic CSRF largely not a concern, and why?

**Answers.**
1. Because the browser automatically attaches the valid session cookie to the forged cross-site request, so the session is genuine; the problem is the request did not originate from your app.
2. The token is a per-session secret your pages include and a foreign page cannot read (same-origin policy), so a forged request lacks a valid token and is rejected.
3. SameSite has edge cases, legitimate cross-site flows, and older-client gaps, so tokens remain the explicit primary defence with SameSite as a second layer.
4. Because redirecting to an attacker-chosen URL lets them use your trusted domain to send victims to phishing/malware sites; redirect only to validated local paths or allow-listed hosts.
5. When auth uses a bearer token in a custom header (not cookies), because CSRF exploits auto-sent cookies and the browser does not auto-attach custom headers to cross-site requests — provided no cookie-based auth fallback exists and CORS is correct.

## Your variation

Demonstrate CSRF on a state-changing endpoint, fix it with a token, then prove the token (not just SameSite) is doing the work by confirming the attack still fails with `SameSite=None` but the token present. Explain in one line what each control defends.

## Workplace note

CSRF and the protective security headers are a standard part of hardening any cookie-authenticated web app, and the judgement that matters is reasoning from *why* each attack works — auto-sent cookies for CSRF, missing browser protections for the header class — so you apply tokens and headers where they are needed and can explain (as in an SPA with header auth) where they are not. That reasoning is what separates a considered client-side hardening from a checklist pasted in.
