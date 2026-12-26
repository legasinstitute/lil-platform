---
id: m3-harden-and-ship-project
lang: en
title: "Project: harden the portal"
minutes: 240
outcomes:
  - "Apply a security checklist to a real app."
  - "Set security headers, validate all input and manage secrets."
  - "Produce a short security review of your own app."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Security pass before customers touch it

Do a proper hardening pass on the portal and write it up. Work a checklist: injection, XSS, access control, auth, headers, secrets, dependencies, errors. Fix what you find and record it in a short **security review** — the kind a real team writes before launch. This write-up plus the hardened app is a standout portfolio piece.

## Concept

A launch security checklist for a web app:

- **Injection**: all DB access parameterised (week 7). No shell/command building from input.
- **XSS**: user text rendered as text; a **Content-Security-Policy** header set.
- **Access control**: every protected route authorises by the logged-in user; no "insecure direct object references".
- **Auth**: hashed passwords, secure cookies, sensible lockout on repeated failures.
- **Security headers**: use **Helmet** (`npm install helmet`; `app.use(helmet())`) to set CSP, `X-Content-Type-Options`, `Referrer-Policy`, etc.
- **Secrets**: only in environment variables; `.env` git-ignored; no keys in client code.
- **Dependencies**: run `npm audit`; update or remove vulnerable packages.
- **Errors**: never leak stack traces or SQL to the client; log them server-side, return a generic message.
- **Transport**: HTTPS in production (your host provides it).

## Watch it done

Kojo adds Helmet, runs `npm audit` and updates two flagged packages, confirms every query is parameterised, checks each protected route authorises by owner, makes the error handler return `{error:"server error"}` instead of a stack trace, and greps the repo for hard-coded secrets (finds none — they are in `.env`). He writes a one-page review: what he checked, what he found, what he fixed, what is out of scope. Done, and documented.

## Lab

1. Work the checklist above against your portal. For each item, confirm it or fix it.
2. Add Helmet; set a Content-Security-Policy. Run `npm audit` and resolve findings. Add a safe error handler.
3. Grep your repo for secrets; move any to `.env`; ensure `.env` is git-ignored and `.env.example` documents the vars as `CHANGE_ME`.
4. Write `SECURITY-REVIEW.md`: each checklist item, status, finding, fix. Commit everything.

## Your variation

Add basic rate-limiting to the login route (e.g. `express-rate-limit`) so an attacker cannot try thousands of passwords, and note it in the review.

## Workplace note

Running a security checklist and writing a short, honest review before shipping is exactly what responsible teams do — and what regulators increasingly require. A junior who hands over "here's the app and here's its security review" is already working like a professional.
