---
id: m3-design-project
lang: en
title: "Project: threat model and secure-design a KFL feature"
minutes: 150
outcomes:
  - "Design a feature securely from scratch."
  - "Threat model and mitigate."
  - "Document the secure design."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Design a new feature secure from the start

Everything this course has taught you so far has been, in one way or another, *fixing* — finding a vulnerability in code that exists and repairing it. This project is different, and it is the one that proves you have internalised the rest: you will design a brand-new feature **secure from the start**, before any code is written. You will threat-model it with STRIDE, shape it with secure-design principles, and hand implementation a design whose security is built in rather than bolted on.

You will combine W9.1 (threat modeling) and W9.2 (secure design) into one deliverable for a new KFL feature, and produce portfolio piece #21: a threat model and secure design that an engineer could build straight from, with every security decision traced back to the threat or principle that justified it. This is the closest thing in the course to how senior security work actually happens — at the whiteboard, before the cost of a mistake has had a chance to grow.

## Before you begin

You need no tools — this is design work — though you should be able to sketch a data-flow diagram and read short code snippets for the parts you make concrete. Have W9.1 and W9.2 fresh, because this project is their union: you will do a full STRIDE threat model *and* apply the secure-design principles to the same feature.

Choose a feature with real security weight. Good candidates for the practice app (KFL): a password-reset flow, a file-upload feature, an admin action, or an API that exposes user data. Pick one with a trust boundary and sensitive data — that is where the interesting design decisions live. This worked example uses a **password-reset** feature, which is rich in exactly the threats and design choices that reward this approach — it is a flow that looks simple, is used everywhere, and has been the source of countless real account-takeover breaches precisely because it was designed without this kind of care. That makes it an ideal teacher: small enough to model completely in one session, consequential enough that every design decision matters. The techniques transfer directly to any other feature you will design — the reset flow is the teacher, not the limit.

## Concept

Designing a feature secure from the start is a single workflow that braids the two previous lessons together:

1. **Describe the feature** — a data-flow diagram showing entities, processes, stores, flows, and trust boundaries (W9.1).
2. **Threat-model it** — walk STRIDE over the boundary-crossing flows, enumerate threats, prioritise by risk (W9.1).
3. **Design the mitigations in** — for each real threat, choose a control, and shape the whole feature with the secure-design principles: least privilege, defence in depth, secure defaults, fail closed, complete mediation, minimal surface (W9.2).
4. **Document the design** — write it so an engineer can implement it directly, with the security decisions and their rationale attached, plus any accepted risks.

The single most useful habit inside this workflow is the "worst case → design decision" pairing: for each flow, name the worst thing an attacker could achieve, then the one design choice that prevents it.

```text
worst case                                   -> design decision that prevents it
attacker resets anyone's password at will    -> token bound to one account, verified on submit
leaked token store hands out valid resets     -> store only the HASH of each token
attacker learns which emails have accounts     -> identical generic response either way
reset link works forever / can be replayed     -> single-use token, 15-minute TTL
```

The discipline that makes this "secure by design" rather than "design, then add security" is that the threats and the principles are inputs to the design, not a review of it afterwards. Done this way, the feature simply never has an insecure version: the first design already bakes in the mitigations, so there is nothing to catch later because there was never a vulnerable draft to begin with. That is a subtly different mindset from everything earlier in the course, which was about *finding and fixing* — here you are *preventing*, and the measure of success is an absence: the bugs that never get written because the design ruled them out. You are not asking "is this design secure?" at the end; you are letting "what can go wrong?" and "what do the principles say?" *shape the design as it forms*. The difference shows up in the result: a feature designed this way has no insecure version that existed first and had to be caught.

A secure design is also honest about what it does not solve. Some threats you mitigate, some you reduce, and some you knowingly accept because the cost of addressing them outweighs the risk — and the design records which is which, so the acceptance is a decision an owner made, not a gap nobody noticed.

| Workflow step         | From       | Output of the step                          |
|-----------------------|------------|---------------------------------------------|
| Describe the feature  | W9.1       | Data-flow diagram with trust boundaries     |
| Threat-model          | W9.1       | Prioritised STRIDE threat table             |
| Design mitigations in | W9.2       | Controls + principle-shaped design          |
| Document              | both       | Implementable spec + decisions + accepted risks |

| Secure-design lens    | Question to ask of the feature              |
|-----------------------|---------------------------------------------|
| Least privilege       | Does each part have only the access it needs? |
| Defence in depth      | If one control fails, what's the next?      |
| Secure defaults       | Is the safe option the default?             |
| Fail closed           | Do error paths deny rather than allow?      |
| Complete mediation    | Is authority checked on every access?       |
| Minimal surface       | Can any endpoint/parameter/flow be removed? |

## Watch it done

Hawa designs the KFL password-reset feature. She uses the same DFD notation from W9.1:

```text
( entity )  external actor   [ process ]  our code   [[ store ]]  data at rest
--- flow -->  data movement   = = boundary  trust boundary
```

She starts with the **diagram** — what is being built and where the trust boundaries are:

```text
( User ) --email--> [ Reset Service ] --create token--> [[ Token Store ]]
   ^                      |                                    |
   |<-- reset link -------|          [ Reset Service ] <--token+newpw--( User )
   = = = trust boundary = = =   (internet | our server)
```

Then she **threat-models** the boundary-crossing flows with STRIDE, prioritised:

```text
threat                                  STRIDE likelihood impact mitigation
guess/enumerate a reset token             S     high     high   long random token, single-use, short TTL
request reset for someone else's account  S     high     med    identical response whether or not email exists
token reused / replayed                   T     med      high   invalidate token on use and on new request
no record of resets (abuse hidden)        R     med      med    audit every reset request and completion
email reveals whether account exists      I     high     med    generic "if an account exists, we sent a link"
reset endpoint flooded                    D     med      med    rate limit per account and per IP
reset lets caller set another's password  E     low      high   bind token to one account; verify on submit
```

Now she **designs the mitigations in**, shaping the feature with the principles rather than patching afterwards:

```text
secure design — KFL password reset
- Token: 256-bit random, single-use, 15-min TTL, stored HASHED (not plaintext)   [least data, W6]
- Flow: request always returns the same generic response                          [no enumeration / info disclosure]
- Binding: token maps to exactly one account; new password applies only to it     [prevents elevation]
- Defaults: token expires and is invalidated on use or on a newer request         [secure defaults, fail closed]
- Mediation: verify token validity + binding on EVERY submit, no caching          [complete mediation]
- Least privilege: reset service can update password hashes only, nothing else    [least privilege]
- Layers: rate limit + token entropy + TTL + audit log                            [defence in depth]
- Surface: one reset endpoint pair; no "admin override reset" path                 [minimise surface]
```

She makes the two decisions that most often go wrong concrete — the token check **fails closed**, and the lookup is **deny-by-default**:

```python
def consume_reset_token(submitted, account_id):
    try:
        rec = token_store.get(hash(submitted))        # look up by HASH of token
        valid = rec and rec.account_id == account_id and not rec.used and not rec.expired()
    except Exception:
        return False                                   # fail CLOSED: any error denies
    if not valid:
        return False                                   # deny-by-default
    rec.mark_used()                                    # single-use: invalidate now
    return True
```

"Error anywhere in that path — store down, malformed token, anything — returns `False`, never a reset. The token is stored hashed, so a leaked token store does not hand out resets. It is single-use and bound to one account."

She shows the other mitigations as the small, concrete pieces they are. The token is generated with a cryptographic random source and only its **hash** is stored:

```python
import secrets, hashlib
raw = secrets.token_urlsafe(32)                    # 256-bit random token (emailed to user)
stored = hashlib.sha256(raw.encode()).hexdigest()  # store the HASH, never the raw token
```

The request endpoint returns an **identical generic response** whether or not the account exists, defeating enumeration:

```python
def request_reset(email):
    account = users.get(email)
    if account:
        send_reset_email(account)                  # only acts if it exists...
    return "If an account exists for that address, we've sent a reset link."  # ...same reply always
```

A **rate limit** caps attempts per account and per IP, blunting flooding and guessing:

```python
def allow(ip, now, limit=5, window=60):
    recent = [t for t in hits[ip] if now - t < window]
    hits[ip] = recent + [now]
    return len(hits[ip]) <= limit                  # deny after `limit` in the window
```

And every request and completion is **audit-logged** (identifiers only, never the token) so abuse is detectable after the fact:

```python
log.info("reset requested account=%s ip=%s", account_id, ip)   # no token, no PII payload
log.info("reset completed account=%s", account_id)
```

"Every principle from last lesson is visible in the design, and every threat from the STRIDE walk has a home — token entropy and hashing, generic responses, single-use binding, rate limiting, audit logging, fail-closed checks. None of it was added afterward; each piece exists because a specific threat or principle put it there." Finally she writes the **implementable spec with its decisions and accepted risks**:

```text
Password-reset design (v1, 2027-01-02, owner: Hawa)
- Diagram + threat table: above
- Mitigations: above, each tied to a threat and a principle
- Accepted risks: a determined attacker who already controls the user's email can
  reset the password — out of scope for this feature; mitigated by the user securing
  their email and by MFA (separate feature). Recorded, not ignored.
- Status: handed to implementation as requirements; revisit if scope changes
```

She sets the feature's **defaults** explicitly, so the safe configuration is the one you get without thinking:

```text
password-reset defaults
token TTL ............ 15 minutes (short)
token use ............ single-use (invalidated on use or on a newer request)
token storage ........ hashed (SHA-256), never plaintext
response ............. generic, identical whether or not the account exists
rate limit ........... 5 requests / account / hour, 20 / IP / hour
admin override ....... none (no backdoor reset path)
```

And she runs the same completeness check from W9.1 before handing it over:

```text
Review
[x] every boundary-crossing flow STRIDE-walked
[x] each high/med threat has a mitigation tied to a principle
[x] accepted risk (email-account takeover) written down with a reason
[x] design concrete enough to implement without re-deciding security
[x] revisit trigger noted (scope growth)
```

"A new engineer can build this directly, and what they build is secure because the security is in the design, not added after. STRIDE found the threats; the principles shaped the feature; the document carries both to whoever writes the code."

## Lab

You will threat-model and secure-design a new feature for the practice app, end to end.

1. **Choose and describe.** Pick a security-weighty feature (password reset, file upload, admin action, data API). Draw its data-flow diagram with trust boundaries.
2. **Threat-model.** Walk STRIDE over the boundary-crossing flows; produce a prioritised threat table (likelihood × impact).
3. **Design the mitigations in.** For each real threat, choose a control, and shape the feature with the secure-design principles. Walk the principles lens table and make sure each is answered.
4. **Make the risky decisions concrete.** Include at least a fail-closed error path and a deny-by-default access check in code, as in *Watch it done*.
5. **Document.** Write the implementable design: diagram, threat table, mitigations (each tied to a threat and a principle), and an honest list of accepted risks with reasons. Commit it. In your note, explain how this differs from designing the feature first and reviewing its security afterwards.

**Try it yourself:** before the full project, write the single worst thing that could happen with your chosen feature, then the one design decision that prevents it. That pairing — worst case to design decision — is the whole method in miniature, and it will anchor the full model.

## Common mistakes

- **Designing first, securing later.** Bolting security onto a finished design means there was an insecure version first — and some of it always survives. Let threats and principles shape the design as it forms.
- **Threat model with no design changes.** If the STRIDE walk does not alter the feature, it was theatre. Every real threat should leave a mark on the design.
- **Principles as a post-hoc checklist.** Ticking "least privilege: yes" at the end is not the same as designing for it. Ask the questions while shaping the feature.
- **Hiding accepted risks.** A design that claims to solve everything is not credible. Name what you accept and why, so it is an owned decision.
- **Skipping the diagram.** Without a DFD you cannot see the trust boundaries, which is where the threats and the key design decisions live.
- **A spec too vague to build.** "Make it secure" is not a design. The output must be concrete enough that an engineer implements it without re-deciding the security.

## Go deeper

This project is a small instance of **"shift left" taken to its limit** — security at the earliest possible point, the design itself, before code. The economics that justified a CI gate over a production fix (W8) apply even more strongly here: a flaw prevented at design time costs a sentence in a document; the same flaw discovered after launch costs a redesign, a migration, and possibly a breach. Secure-by-design is not a luxury for big systems; it is the cheapest security you will ever buy, because it is paid for in thinking rather than rework.

A secure design document is also a *communication* artifact, and that is much of its value. It lets a reviewer check the security reasoning without reading code, lets a new engineer implement without re-deriving the decisions, and lets future-you remember *why* the token is single-use and hashed when someone proposes "simplifying" it. The written rationale — each mitigation tied to a threat and a principle — is what stops a later change from quietly undoing a security decision whose purpose everyone has forgotten. A design that records its *why* defends itself over time.

Finally, this workflow is how security scales from a specialist activity to a team capability. Not every feature gets a formal model, but a team that has internalised the four threat-modeling questions and the design principles applies them *informally* on every design, catching most issues in ordinary conversation and reserving the formal treatment for the high-stakes features. The goal is not more documents; it is engineers who design securely by reflex, with the formal method there for when the stakes justify it. This project builds that reflex by doing it once, deliberately and completely.

## Check yourself

1. What makes a design "secure by design" rather than "designed, then secured"? **Answer:** The threats and secure-design principles are inputs that shape the design as it forms, so there is no insecure earlier version to catch — security is built in, not bolted on.
2. What are the four steps of the secure-design workflow here? **Answer:** Describe the feature (DFD), threat-model it (STRIDE), design the mitigations in (principles), and document an implementable spec with decisions and accepted risks.
3. Why store a reset token hashed and make it single-use with a short TTL? **Answer:** Hashing protects it if the store leaks (least data); single-use and short TTL shrink the window and prevent replay — mitigating spoofing and tampering threats from the STRIDE walk.
4. Why document accepted risks rather than omit them? **Answer:** So the acceptance is an owned, reasoned decision a reviewer can see, not a gap that looks identical to an oversight.
5. Why is secure-by-design the cheapest security? **Answer:** A flaw prevented at design time costs only thinking; the same flaw found after launch costs redesign, migration, and possibly a breach — cost rises sharply the later it is caught.

## Your variation

Add a "what changes if scope grows" note to your design: name one plausible future extension of the feature and the new threat it would introduce, and say which existing design decision already covers it or what you would add. Commit it with the design.

## Workplace note

Designing a feature secure from the start — threat-modeled, shaped by principles, documented so it can be built directly — is the most senior-flavoured skill in application security, and the one that most separates an engineer who *fixes* vulnerabilities from one who *prevents* them. It needs no tools and no budget, only the discipline to spend an hour at the whiteboard asking what could go wrong and letting the answer shape the design. The deliverable from this project — a threat model plus a secure design an engineer could implement unchanged — is exactly the artifact that demonstrates, to a reviewer or an interviewer, that you can own the security of something before it exists. That is the capability the whole course has been building toward, and it is the one an employer is most relieved to find, because it means fewer fires to fight later.

It is worth pausing on why this sits near the end of the course rather than the start. To design a feature secure from scratch, you have to know what goes wrong — the injection, the broken auth, the access-control gap, the crypto misuse, the dependency risk, the things a test would catch — because the threat model is only as good as the threats you can imagine, and secure design is only as good as the failures you know to prevent. Everything earlier was, in a sense, building the vocabulary this project now composes into sentences. An engineer who has fixed these bugs in existing code and then designed a feature that precludes them has closed the loop: they understand the vulnerabilities well enough to build their absence in from the first line. The whole arc of the path has been preparing for exactly this inversion — from reacting to insecure code written by someone else, to producing secure code because the design left no room for the insecure version to exist. A graduate who can do this is not merely employable; they are the person a team wants in the room when a new feature is first sketched, which is where the most expensive mistakes are otherwise made. That is the difference between knowing about security and practising it — and it is the note the application-security path is meant to end on.
