---
id: m2-real-authentication
lang: en
title: "Real authentication"
minutes: 180
outcomes:
  - "Register and log in users with hashed passwords."
  - "Keep users logged in with secure sessions or tokens."
  - "Protect routes and authorise by the logged-in user."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Customer accounts — done safely

Add real accounts to the portal: customers register, log in, and see only *their* parcels. Store passwords the only acceptable way — **hashed**, never in plain text — and keep them logged in with a secure session. Then enforce that a customer can only read their own parcels (the access-control fix from last module). You never type or store a real password yourself; the user sets it.

## Concept

**Never store passwords.** Store a one-way **hash** made with a password-hashing function built for it — **bcrypt** or **argon2** (not MD5/SHA). On register, hash and save; on login, hash the attempt and compare:

```js
import bcrypt from "bcrypt";
const hash = await bcrypt.hash(password, 12);          // on register
const ok   = await bcrypt.compare(attempt, user.hash); // on login
```

**Sessions** keep a user logged in. Two common ways: a **server session** with a cookie (`express-session`), or a signed **JWT** token. Either way the cookie must be `HttpOnly` (JS cannot read it), `Secure` (HTTPS only) and `SameSite`. **Authorise** on every protected route: load the logged-in user from the session and check they own the resource:

```js
app.get("/my/parcels", requireLogin, async (req, res) => {
  res.json(await store.parcelsForCustomer(req.user.id));  // only theirs
});
```

Follow current guidance (NIST SP 800-63B): allow long passphrases, check against breached-password lists, do not force silly composition rules or periodic resets. (You taught this in Online Safety — now you build it.)

## Watch it done

Kojo adds `POST /register` (hash with bcrypt, store user), `POST /login` (compare, start a session, set an `HttpOnly` cookie), and `requireLogin` middleware. `GET /my/parcels` returns only the session user's parcels. He logs in as customer A and cannot fetch customer B's parcel by id — the server checks ownership and returns 403. Passwords in the database are bcrypt hashes, unreadable.

## Lab

1. Add `register` and `login` routes: hash passwords with bcrypt (cost >=12); store only the hash.
2. Start a secure session on login (HttpOnly, SameSite cookie, or a JWT); add `requireLogin` middleware.
3. Add `GET /my/parcels` returning only the logged-in customer's parcels; make single-parcel reads check ownership (403 otherwise).
4. Add login/register forms to the React app; store no password anywhere but the hashing call. Test: register, log in, see only your parcels, and fail to read someone else's. Commit (no real secrets in the repo).

## Your variation

Add logout (destroy the session/clear the cookie) and show the logged-in customer's name in the React NavBar when authenticated, a login link when not.

## Workplace note

Authentication is where juniors most often introduce dangerous bugs. Hashing with bcrypt/argon2, HttpOnly cookies, and server-side ownership checks are the baseline every team expects — getting them right marks you as someone who can be trusted with user data.
