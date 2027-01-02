---
id: m2-idor
lang: en
title: "IDOR and object-level authorization"
minutes: 150
outcomes:
  - "Explain IDOR as a specific, rampant form of broken access control."
  - "Apply object-level authorization on every resource request."
  - "Reject 'hard-to-guess IDs' as a defence and test for IDOR as different users."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Stop users reading each other's data

The most common way real apps leak is devastatingly simple: an endpoint exposes a resource by id (`/invoice/123`), and changing the id to 124 shows someone else's invoice. That is IDOR — insecure direct object reference — a specific form of broken access control. Learn object-level authorization: on every request, verify server-side that the current user may access *that exact object*. Then fix IDOR across a practice app.

## Before you begin

You work in handlers that look up a resource by an id taken from the URL, query string, or body.

```console
$ # browse the app as customer A, watch the ids in the URLs and API calls
GET /api/orders/1041   200   (A's order)
GET /api/orders/1042   200   (B's order — and you are still logged in as A)   <- IDOR
```

The one idea to hold: **an id in a request is attacker-controlled, so exposing a resource by id without an ownership check lets anyone enumerate everyone's data — the fix is to authorize the specific object on every request, never to make the id hard to guess.** IDOR is broken access control in its purest, most common form. The tempting non-fixes — long random ids (UUIDs), obscuring the id, checking only that the user is logged in — all fail, because the real problem is a missing authorization check, not a guessable identifier. The real fix is object-level authorization: for every resource request, the server verifies the current user owns or may access *that exact object*.

## Concept

**IDOR** happens when an app references an object by an identifier the user can change, and fails to check that the user is authorized for that specific object. It is rampant because it is so easy to introduce (you return the object the id names) and so easy to exploit (change the id).

### The fix: object-level authorization

On every request for a resource, verify server-side that the current user may access *that exact object*:

```python
def get_invoice(invoice_id):
    inv = db.invoices.get(invoice_id)
    if inv is None or inv.owner_id != current_user.id:   # object-level check
        abort(404)
    return inv
```

The check is not "is the id valid" or "is the user logged in" but "does this object belong to (or is it shared with) this user?" For shared resources, replace ownership with the real rule (team membership, an ACL, a role that grants access to the class).

### Non-fixes that feel like fixes

| Tempting "fix" | Why it fails |
|---|---|
| Use a UUID / random id | security by obscurity — ids leak in URLs, logs, referrers, APIs; guessing was never the attack |
| Check the user is logged in | that is authentication; any logged-in user still changes the id |
| Hide the id in the UI | the endpoint is still reachable directly |
| Encrypt/encode the id | the reference still maps to the object with no authorization |

The only fix is the authorization check on the object.

### It is everywhere ids appear

IDOR hides in URLs (`/orders/123`), query strings (`?account=5`), request bodies (`{"user_id": 5}`), and especially APIs — the API form, **broken object-level authorization (BOLA)**, tops the OWASP API Security Top 10. Check every place an object is referenced, including ids in POST bodies that the client could swap.

## Watch it done

Hawa logs into the practice app as customer A and opens her invoice at `/api/invoices/1041`. She changes the id to `1042` — customer B's invoice loads. "No ownership check; the handler trusts the id." She adds `inv.owner_id != current_user.id → 404`, and the same request now returns not-found. Then she greps for every handler that looks up by id and finds the same bug in orders, messages and a profile-update that took a `user_id` in the POST body — letting A edit B's profile. She fixes each with an object-level check and writes a test that logs in as A and confirms every one of B's objects is unreachable. "The id was never the secret. The check was always the point."

## Lab

1. **Find every place** the app references an object by an id the user controls (URL, query, body; web and API).
2. **Add object-level authorization** to each: verify server-side that the current user owns or may access that exact object; deny (404) otherwise.
3. **Remove any reliance on guessable/hidden ids** as if it were security; keep the real check.
4. **Verify as different users**: logged in as A, confirm you cannot reach any of B's objects, across the app. Commit the fixes and the cross-user test.

**Try it yourself:** pick the sneakiest IDOR in the app — an id in a POST body or a nested JSON field, not the URL. Change it to another user's id and confirm the unfixed handler acts on the wrong object; then confirm your object-level check blocks it. The IDOR in the request *body* is the one developers miss because it is not visible in the address bar.

## Common mistakes

- "We use UUIDs, so we are safe from IDOR." Ids leak everywhere; guessing was never the attack — the missing check is.
- Checking the URL id but not ids in the request body or nested JSON. Attackers swap those too; check every object reference.
- Fixing the read endpoints but not write/delete. `POST /users/1042/delete` is an IDOR that destroys data; cover all actions, not just GETs.
- Ownership-only checks where sharing exists. If resources can be shared (teams, ACLs), the check must reflect the real access rule, not just `owner_id == me`.
- Testing only as yourself. IDOR is invisible when you only ever use your own ids; you must test as user A against user B's objects.

## Go deeper

IDOR/BOLA is the single most reported class in bug-bounty programmes and API pentests, precisely because it cannot be found by scanners (a tool does not know that order 1042 should belong to someone else) and is trivial to introduce. The durable defences are architectural: scope queries to the user at the data layer (`db.invoices.filter(owner_id=current_user.id).get(id)` so a wrong id simply returns nothing), and/or route every object access through one authorization function that takes `(user, action, object)`. Both make the object-level check the default rather than something each handler must remember.

There is a subtle variant, **mass assignment / parameter pollution**, in the same family: a profile-update endpoint that blindly applies the request body lets an attacker add `"role": "admin"` or `"owner_id": 5` to fields they should not control. The fix is the same spirit — never trust client-supplied identifiers or privileged fields; bind only the fields the user may set, and authorize the object.

**Think it through:** a developer "fixes" IDOR by switching all ids from sequential integers to UUIDs, and the pentester can no longer guess other ids. Is the IDOR fixed? *(No — it is only harder to stumble onto by guessing. The authorization check is still missing, so any time an attacker obtains a valid id another way — from a shared link, a referrer header, an API response, a log, or a colleague — they can still access that object as anyone. UUIDs are fine as identifiers but are not access control; the IDOR is fixed only when the handler verifies the requesting user may access that specific object.)*

## Check yourself

1. What is IDOR, in one sentence?
2. Why are random/UUID ids not a fix for IDOR?
3. What does object-level authorization actually check?
4. Why must you test as different users to find IDOR?
5. Where besides the URL can an IDOR hide?

**Answers.**
1. An app references an object by a user-controllable id and fails to check that the user is authorized for that specific object, so changing the id reaches others' data.
2. Because ids leak in many places and guessing was never the real attack; the missing authorization check is, so obscure ids just make it slightly harder to stumble onto.
3. That the current user owns or is permitted to access *that exact object* (not merely that they are logged in, and not that the id is valid).
4. Because using only your own ids never reveals the bug; you must request user B's objects while authenticated as user A to see whether the check holds.
5. In query strings, request bodies, and nested JSON fields (and especially APIs — BOLA), for read *and* write/delete actions — anywhere an object is referenced by id.

## Your variation

Find the IDOR that lives in a request body or nested JSON field (not the URL), show it acts on the wrong object when unfixed, and prove your object-level check blocks it. Explain in one line why body-based IDOR is the one developers most often miss.

## Workplace note

IDOR/BOLA is the most common serious bug in real web and API apps and the top earner in bug bounties, because it is trivial to introduce and invisible to tools. Enforcing object-level authorization — scoping queries to the user, routing access through one authorize function, and testing as different users — is exactly the defensive skill that closes the leak where most real apps actually bleed data.
