---
id: m3-access-project
lang: en
title: "Project: enforce correct access control across an app"
minutes: 150
outcomes:
  - "Audit every resource and action in an app for authorization."
  - "Fix gaps consistently, centralising checks so they cannot be forgotten."
  - "Prove access control holds by testing as different users across the app."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Prove the app's access control holds

Audit every resource and action in a practice app for authorization, fix the gaps consistently — ideally centralising the checks so none can be forgotten — and then *prove* it by testing as different users: logged in as A, you must not reach B's data or any admin action, anywhere. This cross-user testing is how access control is actually proven, and it is your Week 4 proof.

## Before you begin

You work across the whole app: every route, every API endpoint, every action. You will need at least two ordinary users and one admin to test with.

```console
$ # build an access-control matrix: rows = actions, cols = roles/users, cells = allowed?
$ # then test every cell, especially the ones that should be DENIED
```

The one idea to hold: **access control is proven not by reading the code but by testing as different users — the matrix of who-can-do-what, with every should-be-denied cell actually tried.** Missions 1 and 2 gave you the rules (server-side, deny-by-default, object-level) and the fixes (authorization checks, centralised). This project is the audit and the proof: enumerate every action and role, build the intended access matrix, centralise the enforcement so a missing check cannot hide, and then *verify* by logging in as each user and attempting every denied cell. The cross-user test is the deliverable that turns "we think access control is fine" into "we proved A cannot reach B's data anywhere."

## Concept

### 1. Audit: build the access matrix

List every action (route/endpoint/operation) and every role/relationship, and record the intended rule:

```text
action                         customer(own)  customer(other's)  staff  admin
GET  /orders/:id                 allow            DENY            allow  allow
POST /orders/:id/cancel          allow            DENY            allow  allow
GET  /admin/users                 DENY            DENY             DENY  allow
POST /users/:id/role              DENY            DENY             DENY  allow
```

The valuable cells are the **DENY** ones — the access that must *not* happen.

### 2. Fix consistently, centralise

For each action, enforce the rule server-side and deny-by-default. Then centralise so a missing check is visible and new actions are closed until a rule exists:

```python
@app.route("/api/orders/<int:oid>/cancel", methods=["POST"])
@authorize("order:cancel")        # one layer every route passes; deny-by-default
def cancel_order(oid):
    order = require_object(db.orders, oid, owner=current_user)  # object-level, 404 if not yours
    order.cancel()
```

### 3. Prove by testing as different users

Code review finds some gaps; the proof is behavioural. For every DENY cell in the matrix, actually attempt it as the wrong user and confirm it is refused:

```text
as customer A:
  GET  /orders/<B's id>        -> 404  ✓ (object-level)
  GET  /admin/users            -> 403  ✓ (role)
  POST /users/<B's id>/role    -> 403  ✓ (role)   <- the write path, not just reads
as staff:
  POST /users/<id>/role        -> 403  ✓ (admin-only)
```

An access-control matrix with every DENY cell tested and passing is proof; anything less is hope.

## Watch it done

Hawa audits the practice app into an access matrix and immediately spots three unchecked DENY cells: any customer can read another's order (object-level gap), any customer can hit an admin user-list endpoint that the UI merely hid (role gap), and staff can change roles (should be admin-only). She centralises enforcement behind one `@authorize` decorator plus an object-level `require_object` helper, so every route passes the same gate and new routes are closed until given a rule. Then she logs in as customer A, as customer B, as staff, and as admin, and walks every DENY cell — the ones that should be refused. Two more gaps surface only in the cross-user test (a write endpoint the review missed). "Reading the code found most of it; testing as different users found the rest — and the rest is what would have leaked."

## Lab: Week 4 proof

1. **Audit** every action/role into an access-control matrix, marking each cell allow/deny; highlight the DENY cells.
2. **Fix** each action server-side, deny-by-default, object-level, and **centralise** the enforcement.
3. **Prove** it: log in as at least two customers, staff, and admin, and attempt **every DENY cell**; record the result.
4. **Commit `access-control.md`** — the matrix, the centralised enforcement, and the cross-user test results. This is portfolio piece #6.

**Try it yourself:** before you test, predict which DENY cell you are *least* sure is actually enforced, and test that one first. It is usually a write/delete endpoint or an API route that the UI never exposes — the place a code read glides over and a cross-user test catches. Finding the gap you predicted is how you learn where your own blind spots are.

## Common mistakes

- Auditing only the allow cells. The deny cells — what must *not* happen — are the ones that leak; test those hardest.
- Proving by code review alone. Review misses endpoints and body-based object references; the cross-user behavioural test is the proof.
- Testing only read endpoints. Write/delete/role-change endpoints are where the worst access-control bugs live; include them.
- Leaving enforcement scattered. One forgotten handler is a hole; centralise so every route passes the same gate and new ones are closed by default.
- Testing only as yourself. You must act as A against B's objects and as a non-admin against admin actions, or the bugs stay invisible.

## Go deeper

A centralised authorization layer pays a second dividend: it makes access control *testable as data*. Once every route passes one `@authorize(permission)` gate and the intended matrix is written down, you can generate tests from the matrix — for every (user, action) pair the matrix marks DENY, assert the request is refused. That turns your one-time cross-user walk into a regression suite, so a future change that accidentally opens an endpoint fails the build, exactly as the injection CI guardrail did for Week 2. Security that is proven once and then protected by tests is the only kind that stays true.

The hardest real-world access control is relationships, not roles: "a manager can see their reports' records," "a user can see a document shared with their team." Pure RBAC cannot express these; you need the object's relationship to the user (ABAC). Designing the authorization layer to take `(user, action, object)` — so the rule can consult ownership, team membership or an ACL — is what lets it handle the relationship cases that role checks alone cannot, and it is where mature authorization systems (and products like OPA) head.

**Think it through:** your code review passed, every handler visibly has an `@authorize` decorator, yet the cross-user test finds customer A can cancel customer B's order. What kind of gap does that reveal, and why did review miss it? *(An object-level gap: the decorator checked the *role* (customer may cancel orders) but the handler did not check that *this* order belongs to A — so `@authorize("order:cancel")` passed while the object ownership did not. Review missed it because the decorator being present looks correct; only testing as A against B's order reveals the missing object check. The lesson: role authorization and object-level authorization are two checks, and a present role-gate can hide an absent ownership check — which is exactly why behavioural cross-user testing is the proof, not the decorator.)*

## Check yourself

1. Why is cross-user testing the proof of access control, not code review?
2. Which cells of the access matrix matter most, and why?
3. Why centralise enforcement behind one gate?
4. Why must write/delete endpoints be tested, not just reads?
5. How does a written matrix plus a central gate let you *keep* access control correct?

**Answers.**
1. Because review misses endpoints, body-based references, and object-level gaps hidden behind a present role-gate; only attempting a denied action as the wrong user shows whether it is actually refused.
2. The DENY cells — the access that must not happen; those are where leaks occur, so they must each be tried and confirmed refused.
3. So every route passes the same deny-by-default check and a missing rule is visible (and a new endpoint is closed until given one), instead of relying on each handler to remember.
4. Because the most damaging access-control bugs are actions (cancel, delete, change role) reachable by the wrong user, and reads-only testing misses them.
5. You generate regression tests from the matrix (every DENY pair must be refused), so a future change that opens an endpoint fails the build — proving it once and protecting it thereafter.

## Your variation

Build the app's access-control matrix, then pick the DENY cell you are least sure is enforced and test it first; report whether it held, and whether it was a role gap or an object-level gap. Explain in one line why a present `@authorize` decorator can still hide a missing ownership check.

## Workplace note

Auditing access control into a matrix, centralising enforcement, and proving it by testing as different users is core application-security work and the clearest way to close the #1 OWASP category. "We tested every deny cell as the wrong user and they all refused, and the matrix now generates regression tests" is the kind of evidence a security engineer provides and a team — and an auditor — can actually trust.
