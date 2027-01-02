---
id: m2-secure-design
lang: en
title: "Secure design principles"
minutes: 150
outcomes:
  - "Apply secure design principles."
  - "Design in defence in depth."
  - "Choose secure defaults."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Build it right by default

Threat modeling tells you what could go wrong with a specific design. Secure design principles are the other half: a small set of timeless rules that, applied from the start, stop whole categories of "what could go wrong" from ever arising. They are not a checklist of bugs to avoid — they are a way of shaping a system so that the safe path is the default path and a single mistake does not become a breach.

Your job is to learn these principles and apply them as you design: least privilege, defence in depth, secure defaults, failing securely, and keeping the design simple. By the end you will be able to take a design and make it meaningfully safer by applying them — and recognise, in any system, where they were followed and where they were not.

## Before you begin

You need only a design to reason about and, for a few examples, the ability to read a short Python snippet. No tools are required; these principles are about how you *shape* a system, and they apply in every language and stack.

Most of these principles were articulated by Saltzer and Schroeder in 1975 and have held up for half a century — which tells you something about how fundamental they are. You have already met several of them in passing this course (deny-by-default in W4, secure defaults for cookies in W5, least data in W6). This lesson gathers them into one toolkit you apply deliberately. Keep the practice app's login or a similar feature in mind as a worked example.

## Concept

A secure design makes the secure behaviour the easy, default behaviour, and limits the blast radius when something fails. The core principles:

**Least privilege.** Every component, user, and process gets the minimum access it needs to do its job, and no more. A report service that only reads data gets a read-only database account; a token scoped to one action cannot do others. When something is compromised, least privilege is what decides whether the damage is a scratch or a catastrophe.

**Defence in depth.** Never rely on a single control. Layer them, so that if one fails another still stands: validate input *and* use parameterised queries *and* run with a low-privilege DB account. No layer is trusted to be perfect; the stack is what protects you.

**Secure defaults.** The out-of-the-box configuration is the safe one. Features that carry risk are off until explicitly enabled; cookies are `Secure`/`HttpOnly` by default; permissions start closed. Most users never change defaults, so the default *is* the security posture for the majority.

**Fail securely (fail closed).** When something goes wrong — a service is down, a check throws — the system denies rather than allows. An authorization check that errors must default to *deny*, never to *allow*. Failing open is how an outage becomes a breach.

**Economy of mechanism (keep it simple).** The simpler the design, the fewer places a flaw can hide and the easier it is to reason about. Complexity is the enemy of security; every extra option, path, and special case is attack surface and a chance to get it wrong.

**Complete mediation.** Check authority on *every* access, not just the first. Do not cache "this user is allowed" and skip the check later; the user's rights may have changed, and the skipped check is the hole.

**Separation of duties / privilege.** Require more than one condition or party for the most sensitive actions, so a single compromised account or mistake cannot do maximum damage alone.

**Minimise the attack surface.** Every endpoint, parameter, feature, and dependency is a way in. The smallest system that does the job is the safest; remove what you do not need.

**Open design.** Security must not depend on the design being secret ("security through obscurity"). Assume the attacker knows how the system works; the secrecy lives only in the keys, not the mechanism.

| Principle             | In one line                                  | Example in the app                          |
|-----------------------|----------------------------------------------|---------------------------------------------|
| Least privilege       | Minimum access needed, no more               | Read-only DB user for a reporting service   |
| Defence in depth      | Layer controls; no single point of trust     | Validate input *and* parameterise *and* scope DB |
| Secure defaults       | Safe out of the box; risk is opt-in          | Cookies `Secure`/`HttpOnly` by default      |
| Fail securely         | Deny on error, never default to allow        | Authz check throws → return `False`         |
| Economy of mechanism  | Keep it simple; less to get wrong            | One auth path, not five special cases       |
| Complete mediation    | Check authority on every access              | Re-check on each request, never cache allow |
| Separation of duties  | Two conditions for the riskiest actions      | Large refund needs a second approver        |
| Minimise attack surface | Remove what you don't need                 | Drop the unused endpoint and dependency     |
| Open design           | No security through obscurity                | Secrecy in keys, not in the algorithm       |

And because principles are easiest to remember by their failure mode, here is what *violating* each looks like in the wild:

| Principle             | What a violation looks like                  |
|-----------------------|----------------------------------------------|
| Least privilege       | One admin DB account used by every service   |
| Defence in depth      | "The firewall will stop it" — one control    |
| Secure defaults       | Debug mode / open CORS on by default         |
| Fail securely         | `except: return True` on an auth check       |
| Economy of mechanism  | Five overlapping code paths for one action   |
| Complete mediation    | Check once at login, trust forever after     |
| Separation of duties  | One person can both request and approve      |
| Minimise attack surface | An undocumented `/debug` endpoint left on  |
| Open design           | "They'll never figure out our URL scheme"    |

## Watch it done

Hawa reviews a draft design for a KFL admin action and improves it principle by principle. First, **fail securely** — the draft's authorization helper returns `True` when the policy service is unavailable, which is exactly backwards:

```python
# BEFORE — fails OPEN (an outage becomes a breach)
def authorize(user, resource):
    try:
        return check_policy(user, resource)
    except Exception:
        return True            # BAD: default allow on error
```

```python
# AFTER — fails CLOSED (deny on error)
def authorize(user, resource):
    try:
        return check_policy(user, resource)
    except Exception:
        return False           # deny on error; an outage blocks, never opens
```

```text
fail-open   -> True     # attacker benefits from the outage
fail-closed -> False    # safe
```

"If the policy service is down, the answer is *no*," she says. "Failing open means every outage is a free pass. One line, and it decides whether a bad day is an inconvenience or an incident."

Next, **secure defaults** — the feature's settings should be safe unless someone deliberately loosens them:

```python
def make_cookie(secure=True, httponly=True, samesite="Lax"):   # safe unless overridden
    return dict(secure=secure, httponly=httponly, samesite=samesite)

print(make_cookie())
```

```text
{'secure': True, 'httponly': True, 'samesite': 'Lax'}
```

"Nobody changes defaults. So the default must be the secure setting — here, cookies locked down out of the box. A developer who wants something riskier has to ask for it explicitly, which is a reviewable decision."

Then **least privilege and deny-by-default** together — the action checks a closed allow-list, and runs with the narrowest rights:

```python
ALLOWED = {"report:read"}                 # everything not listed is denied
def can(action):
    return action in ALLOWED              # deny-by-default

print("report:read ->", can("report:read"), "| user:delete ->", can("user:delete"))
```

```text
report:read -> True | user:delete -> False
```

"The service can read reports and nothing else. If it is ever compromised, the attacker inherits *read reports* — not *delete users*. Deny-by-default means adding a capability is a deliberate act, and forgetting to add one fails safe."

Then **defence in depth** — she does not rely on any single control for the admin action:

```text
admin action defence layers:
  1. authenticated session (W3)          — who are you?
  2. deny-by-default authorization (W4)   — are you allowed?  [fails closed]
  3. input validation + parameterised SQL — is the request well-formed & safe?
  4. low-privilege DB account             — blast radius if all else fails
  5. audit log of the action              — detect & investigate
```

"Five layers. An attacker has to beat all of them, and if they beat one, the next still stands. No layer is trusted to be perfect — that is the whole idea." Finally she applies **economy of mechanism and minimise attack surface** by cutting a half-used alternate code path and an unused endpoint:

```text
removed: legacy /admin/quick endpoint (undocumented, unauthenticated)
removed: "god mode" debug flag that bypassed authz
result:  one auth path, fewer branches, smaller surface, less to get wrong
```

"The most secure code is the code that is not there. Every path I delete is a path nobody can attack. Safe by default, deny on error, least privilege, layered, and simple — that is secure design."

## Lab

You will apply the principles to a feature's design.

1. **Pick a design.** Take a feature of the practice app (the one you threat-modeled in W9.1 is ideal) and write down its current design.
2. **Walk the principles.** For each principle in the table, ask whether the design honours it. Note every place it does not: a fail-open path, a risky default, a component with more privilege than it needs, a single undefended control, unnecessary surface.
3. **Redesign.** Fix each gap: make defaults safe, make error paths fail closed, reduce privileges to the minimum, add layers so no single control is load-bearing, and delete surface you do not need.
4. **Show fail-closed and deny-by-default concretely.** Include at least one code-level example of each (as in *Watch it done*).
5. **Document.** Write up the improved design, annotated with which principle drove each change, and commit it. In your note, explain in your own words why "fail securely" matters and give one example of failing open turning an outage into a breach.

**Try it yourself:** find one `try/except` in the practice app that guards an access or security decision, and check which way it fails. If the `except` branch allows the action, you have found a fail-open bug — the most consequential one-line fix in this lesson.

## Common mistakes

- **Failing open.** An error path that allows instead of denies turns every outage into a bypass. Security decisions fail closed.
- **Risky defaults.** Shipping with the insecure option on by default means most deployments are insecure, because most never change defaults.
- **Over-privilege "to avoid problems".** Giving a component broad access because scoping is fiddly maximises the blast radius of any compromise. Scope it down.
- **Single-control trust.** "The WAF will catch it" or "the front end validates" is one layer. Layer controls so no single failure is fatal.
- **Security through obscurity.** Relying on attackers not knowing how the system works. Assume they do; put the secrecy in the keys.
- **Complexity creep.** Every special case and extra option is attack surface. Prefer the simplest design that meets the need.

## Go deeper

These principles are not independent; they reinforce each other. Least privilege makes defence in depth stronger (each layer leaks less when breached); secure defaults plus economy of mechanism mean fewer knobs to set wrong; failing closed plus complete mediation means the system is safe both when a check errors and on every repeated access. Applied together they produce a design where the *absence* of an explicit mistake is safe — the opposite of a design where safety depends on remembering to do something on every path.

**Zero trust** is a modern architecture built almost entirely from these classics: it assumes no part of the network is inherently trusted (open design, least privilege), authenticates and authorises every request (complete mediation), and grants the narrowest access per request (least privilege again). When you hear "zero trust," hear Saltzer and Schroeder restated for networks that no longer have a safe inside — evidence that the 1975 principles scale to problems their authors never imagined.

Three of these principles are worth seeing in code, because they are the ones most often intended and least often implemented correctly. **Complete mediation** means the authority check runs on *every* access, never cached from a first success:

```python
def handle(request, check):
    if not check(request.user, request.resource):   # checked on EVERY request
        return "403"
    return "ok"
```

**Separation of duties** requires two distinct parties for the most sensitive actions, so one compromised account cannot act alone:

```python
def approve_refund(amount, approvers):
    if amount > 1000 and len(set(approvers)) < 2:
        return "needs second approver"              # one person cannot do it alone
    return "approved"
```

And **least privilege** is enforced at the boundary — the database grant itself, not just the code:

```sql
-- the reporting service's DB account can read, and nothing else
GRANT SELECT ON reports TO reporting_service;       -- no INSERT/UPDATE/DELETE, no other tables
```

Each is a few lines, and each decides whether a single failure stays contained or becomes a breach.

The hardest of these to hold onto is economy of mechanism, because every feature request, every special case, and every "quick flag" pushes against it. Complexity accumulates quietly, and each increment seems harmless, but the compound result is a system no one fully understands — which is the same as a system no one can secure. Treating simplicity as a security property, and defending it against well-meaning additions, is one of the quiet marks of a senior engineer. The endpoint you decline to add is the vulnerability you will never have to fix.

A useful way to internalise all nine is to notice that they answer two different questions. Some — least privilege, defence in depth, separation of duties, minimise attack surface — are about *limiting blast radius*: they assume something will go wrong and work to keep the damage small. Others — secure defaults, fail closed, complete mediation, economy of mechanism, open design — are about *making the safe path the default path*: they work to ensure that the absence of a deliberate mistake is already safe. A strong design uses both families together, because they cover different failure modes: the blast-radius principles save you when a control is breached, and the safe-default principles save you when a developer simply forgets. The worst breaches usually involve a failure of both at once — an over-privileged component (no blast-radius limit) reached through a fail-open check (no safe default) — which is why designing with the whole set, rather than a favourite few, is what actually holds up.

## Check yourself

1. What does "fail securely" mean, and why does it matter? **Answer:** When something errors or is unavailable, the system denies rather than allows; failing open turns an outage into a bypass, so security decisions must default to deny.
2. Why must defaults be the secure option? **Answer:** Most deployments never change defaults, so the default configuration is the real security posture for the majority of users.
3. What is defence in depth? **Answer:** Layering multiple independent controls so that if one fails, another still protects the system — no single control is trusted to be perfect.
4. How does least privilege limit damage? **Answer:** A compromised component or account can only do what it was granted; scoping access to the minimum keeps a breach small rather than total.
5. Why is "security through obscurity" rejected by open design? **Answer:** Security must survive the attacker knowing how the system works; secrecy belongs in the keys, not the mechanism, because mechanisms leak and keys can be rotated.

## Your variation

Pick two principles from the table and describe, for the practice app, a concrete change each one drives in the design — and what specific attack or failure that change prevents. Commit it with your redesign.

## Workplace note

Secure design principles are what let an engineer make a system safe *by construction* rather than by patching bugs after the fact. They need no tools and belong in every design discussion: "does this fail closed?", "is this the least privilege it needs?", "what's the second layer if this one fails?", "can we make the safe thing the default?" are questions a strong engineer asks reflexively. Because they are timeless and stack-independent, mastering them pays off on every system you will ever build — and recognising where a design violates them is exactly the judgement that design reviews and senior interviews are looking for. Unlike a specific vulnerability class, which may fade as frameworks improve, these principles have outlasted fifty years of changing technology and will outlast whatever comes next, because they are about the shape of safe systems rather than the bug of the moment.
