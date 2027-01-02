---
id: m1-authz
lang: en
title: "Authorization: enforcing who can do what"
minutes: 150
outcomes:
  - "Distinguish authentication from authorization and explain why authorization is the #1 risk."
  - "Enforce access control server-side, deny-by-default, on every request."
  - "Check authorization for the specific resource and action, not just that the user is logged in."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Enforce who can do what

Authentication proves *who* a user is; authorization decides *what* they may do — and broken access control is the number-one web vulnerability on the OWASP Top 10. Learn to enforce it correctly: server-side, deny-by-default, on every request, for the specific resource and action. Then fix broken access control in a practice app and centralise the checks so they cannot be forgotten.

## Before you begin

You work in the practice app's request handlers — the functions that serve `/orders`, `/admin`, `/profile`. The examples are framework-neutral pseudo-Python.

```console
$ grep -rnE "@app.route|def .*(request|id)" app.py | head
app.py:120: @app.route("/api/orders/<int:order_id>")
app.py:121: def get_order(order_id):          # does it check the order belongs to the caller?
```

The one idea to hold: **being logged in is not permission — every request must check that *this* user may perform *this* action on *this* object, server-side, and deny by default.** The most common serious web bug is an app that authenticates well and then forgets to authorize: it confirms you are *someone* and serves the resource without checking it is *yours*. Hiding a button or a menu item is not access control, because the attacker sends the request directly; the check must live on the server, run on every request, and start from "deny unless explicitly allowed." Get that discipline and you close the category that tops the Top 10.

## Concept

**Authentication** = proving identity (Week 3). **Authorization** = deciding what that identity may do. Confusing or under-enforcing the second is the most common serious web vulnerability.

### Three rules

1. **Server-side, every request.** The client cannot be trusted — hiding a button or disabling a field is UX, not security, because the attacker sends the HTTP request directly. Every protected action checks authorization on the server.
2. **Deny by default.** Access is denied unless a rule explicitly allows it. A new endpoint added without a rule should be *closed*, not open — the opposite of the common "allow unless denied" that leaks new features.
3. **Resource- and action-specific.** "Is the user logged in?" is not enough. The check is "may *this* user perform *this* action on *this* object?"

### The classic failure

```python
@app.route("/api/orders/<int:order_id>")
@login_required                      # authenticated… but authorized?
def get_order(order_id):
    return db.orders.get(order_id)   # VULNERABLE: returns ANY order to ANY logged-in user
```

`@login_required` checks authentication only. Any logged-in user can read any order by changing the id. The fix checks the object belongs to the caller:

```python
@app.route("/api/orders/<int:order_id>")
@login_required
def get_order(order_id):
    order = db.orders.get(order_id)
    if order is None or order.customer_id != current_user.id:
        abort(404)                   # deny-by-default; 404 not 403 to avoid leaking existence
    return order
```

### Roles and rules

Real apps have roles (customer, staff, admin) and rules per action. The danger is scattering `if user.role == "admin"` checks through the codebase — easy to forget one. Prefer a **central** authorization layer (a policy function, middleware, or decorator like `@require(permission)`) so that every route is checked the same way and a missing check is visible.

## Watch it done

Hawa opens the practice app and logs in as an ordinary customer. She requests `/api/orders/1041` (hers), then changes it to `1042` — and reads another customer's order. "Authenticated, not authorized," she says. The handler used `@login_required` and stopped there. She adds an ownership check (`order.customer_id != current_user.id → 404`), then notices the same gap on three more endpoints and refactors to a single `@authorize` decorator that every route must pass, deny-by-default. "Now a new endpoint is closed until someone writes its rule — which is exactly the failure mode we want: forget the rule and it is locked, not open."

## Lab

1. **Find** the app's protected actions and how each checks access (look for `@login_required`-only handlers, role checks, and object lookups by id).
2. **Fix** each to enforce authorization **server-side**, **deny-by-default**, for the **specific resource and action**.
3. **Centralise** the checks (a decorator/middleware/policy) so a missing check is obvious and new endpoints are closed by default.
4. **Verify** by requesting another user's resource and an admin action as a non-admin; both must be denied. Commit with the before/after.

**Try it yourself:** add a brand-new endpoint to the app and *forget* to add an authorization rule. With your centralised deny-by-default layer, it should be inaccessible (denied) rather than open. If your new endpoint is reachable without a rule, your model is "allow unless denied" — fix that, because it means every future feature ships open until someone remembers to lock it.

## Common mistakes

- Relying on the UI to hide actions. A hidden button still has a reachable endpoint; authorization must be server-side.
- Checking authentication and calling it authorization. `@login_required` alone lets any user reach any object; you must check the specific object and action.
- Allow-by-default. New or forgotten endpoints end up open; deny-by-default makes the safe state the default.
- Scattering role checks through handlers. One forgotten check is a hole; centralise so every route is checked uniformly.
- Returning 403 (forbidden) where it leaks existence. For object-level denials, a 404 avoids telling the attacker the object exists; choose the response deliberately.

## Go deeper

Access control comes in flavours worth naming: **RBAC** (role-based — permissions attached to roles like admin/staff/customer) is the common default; **ABAC** (attribute-based — decisions from attributes like "owner", "same department", "business hours") handles the object-level "is this *yours*" question that pure roles miss. Most real bugs are object-level ("may this user touch this specific record?"), which is why RBAC alone is not enough — you almost always also need the ownership/relationship check.

Centralisation is the structural lesson. Scattered checks fail the same way scattered input-sanitisation does: eventually someone forgets one. A single policy layer — every request passes through one authorize step that is deny-by-default — turns "did we remember to check this endpoint?" into "is this endpoint in the policy?", which a test can enforce. This is the access-control echo of parameterisation: make the safe path the only path.

**Think it through:** your app checks `user.role == "admin"` on the admin dashboard, and it works. A pentester still deletes another customer's account while logged in as a plain customer. How? *(Through a non-dashboard endpoint — e.g. `POST /api/users/1042/delete` or an API route — that has the object operation but no authorization check, because the role check was only added to the dashboard UI path. The attacker calls the endpoint directly. The lesson: authorization must be on the *action/endpoint*, server-side and object-level, not on the UI that usually reaches it; a role check guarding one path while the underlying action is reachable by another is broken access control.)*

## Check yourself

1. What is the difference between authentication and authorization?
2. Why is hiding a button in the UI not access control?
3. What does deny-by-default mean and why does it matter for new endpoints?
4. Why is "is the user logged in?" insufficient?
5. Why centralise authorization rather than check per handler?

**Answers.**
1. Authentication proves *who* the user is; authorization decides *what* that identity may do — the second is where most serious web bugs live.
2. Because the attacker sends the HTTP request directly without using your UI, so any check that lives only in the client is skipped; the check must be server-side.
3. Access is denied unless a rule explicitly allows it, so a new or forgotten endpoint is closed (safe) by default rather than open (leaking) — the safe state is the default.
4. Because it checks authentication only; you must also check that *this* user may perform *this* action on *this specific object*, or any logged-in user can reach anyone's data.
5. Because scattered checks are easily forgotten (one miss is a hole); a single deny-by-default policy layer makes every route checked uniformly and a missing rule visible/testable.

## Your variation

Add a new endpoint and forget its authorization rule; show that with your centralised deny-by-default layer it is inaccessible. Then explain in two sentences why "allow unless denied" would have shipped that endpoint open, and what that means for every future feature.

## Workplace note

Broken access control is #1 on the OWASP Top 10 because the check is the one most often missing, and because scanners cannot find it — only someone who enforces it server-side, deny-by-default, object-level, and centrally can. Being the engineer who refactors scattered checks into one policy layer, so new features are closed until authorized, is exactly the contribution that closes the most damaging category of web bug.
