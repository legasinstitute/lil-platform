---
id: m1-threat-model
lang: en
title: "Threat modeling with STRIDE"
minutes: 150
outcomes:
  - "Threat model a system."
  - "Apply STRIDE."
  - "Identify threats and mitigations at design time."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Find the holes before we build them

Every bug you have fixed this course was cheaper to prevent than to patch. The cheapest moment of all is *before any code exists* — at design time, when changing the plan costs a conversation instead of a rewrite. **Threat modeling** is the structured way to spend that moment well: sit with a design, ask systematically what could go wrong, and decide what to do about it, all on a whiteboard.

Your job this week begins with threat modeling using **STRIDE**, a checklist that makes "what could go wrong?" thorough instead of whatever the most anxious person in the room happened to think of. By the end you will model a feature, enumerate its threats, and write down the mitigations — the security work that happens before the first line of code.

## Before you begin

You need no tools and no code for the core of this lesson — threat modeling is thinking made systematic, done with a diagram and a checklist. You should, however, be comfortable sketching a simple **data-flow diagram**: boxes for the parts of a system and arrows for the data moving between them. A pen and paper, or any diagram tool, is enough.

It helps to have a concrete feature in mind. We will use a login feature for the practice app (KFL) throughout, because authentication is rich with threats and you already understand it from W3. One more bit of framing before you start: threat modeling is not about predicting *the* attack that will happen — nobody can — but about being *systematic* enough that you are not surprised by a whole category of attack you simply never considered. The value is in the coverage, not in clairvoyance, and a model that makes you consider a category you would otherwise have skipped has already earned its hour. Keep that feature in your head as you read: a user submitting a username and password to a server that checks them against a database and issues a session.

## Concept

Threat modeling answers four questions, in order (the framing popularised by Adam Shostack):

1. **What are we building?** — describe the design, usually as a data-flow diagram.
2. **What can go wrong?** — enumerate threats systematically (this is where STRIDE comes in).
3. **What are we going to do about it?** — decide a mitigation for each threat worth addressing.
4. **Did we do a good job?** — review the model for completeness.

**Step 1: draw the system.** A **data-flow diagram** (DFD) has four kinds of element: *external entities* (users, other systems), *processes* (your code — a server, a service), *data stores* (databases, files), and *data flows* (the arrows between them). The most important lines on the diagram are the **trust boundaries** — the places where data crosses from less-trusted to more-trusted (the internet to your server, your server to the database). Threats cluster on the flows that cross a trust boundary, because that is where an attacker's input meets your trust.

A small, shared notation keeps the diagram readable:

```text
DFD notation
( entity )     external actor you don't control (user, 3rd-party API)
[ process ]    your code (a service, a handler)
[[ store ]]    data at rest (database, file, cache)
--- flow -->   data moving between elements
= = boundary   trust boundary: less-trusted on one side, more on the other
```

**Step 2: apply STRIDE.** STRIDE is a mnemonic for six threat categories, each the violation of one security property. You walk each element and each flow and ask, "can this be Spoofed? Tampered? …" — and the checklist makes sure you do not forget a category.

| STRIDE threat            | Violates property   | Example against the login feature          | Typical mitigation                   |
|--------------------------|---------------------|--------------------------------------------|--------------------------------------|
| **S**poofing             | Authentication      | Attacker logs in as another user           | Strong auth, MFA, session binding    |
| **T**ampering            | Integrity           | Request body altered in transit            | TLS, input validation, signing       |
| **R**epudiation          | Non-repudiation     | User denies an action; no record exists    | Audit logs, signed, tamper-evident   |
| **I**nformation disclosure | Confidentiality   | Error leaks a password hash or stack trace | Encryption, least data, safe errors  |
| **D**enial of service    | Availability        | Login flooded; legitimate users locked out | Rate limiting, quotas, timeouts      |
| **E**levation of privilege | Authorization     | Normal user reaches an admin function      | Deny-by-default authz, checks (W4)   |

**Step 3: prioritise and mitigate.** You will find more threats than you can address at once, so rank them by risk — roughly likelihood × impact — and decide for each: mitigate (add a control), eliminate (remove the feature/flow), transfer (push the risk elsewhere), or accept (with a written reason). Low-likelihood, low-impact threats may be accepted; high-impact threats on a boundary flow get a mitigation.

| Impact \ Likelihood | High likelihood         | Low likelihood           |
|---------------------|-------------------------|--------------------------|
| High impact         | Mitigate now            | Mitigate / plan          |
| Low impact          | Mitigate if cheap       | Accept, with a reason    |

When you need a finer score than the matrix, **DREAD** prompts five questions you rate and average:

```text
DREAD (rate each 1-3, average for a rough score)
Damage          — how bad if exploited?
Reproducibility — how reliably can it be repeated?
Exploitability  — how hard to pull off?
Affected users  — how many are hit?
Discoverability — how easy to find?
```

**Step 4: review.** Check that every boundary-crossing flow was STRIDE-walked, every high-risk threat has an owner and a mitigation, and the model is written down where the team will use it. A short completeness checklist keeps the review honest:

```text
Review checklist
[ ] every element and boundary-crossing flow walked through all 6 STRIDE letters
[ ] each high/med-risk threat has a named mitigation and an owner
[ ] accepted risks are written down with a reason
[ ] the model is stored where implementation will actually read it
[ ] re-run when the design changes
```

Threat modeling is only valuable if it changes the design.

## Watch it done

Hawa threat-models the KFL login feature before it is built. She draws the DFD first — the answer to "what are we building?":

```text
( User ) --username/password--> [ Login Service ] --query--> [[ User DB ]]
   ^                                   |
   |-------------- session ------------|
   = = = = trust boundary = = = =   (internet  |  our server)
```

"External entity: the user. Process: the login service — my code. Data store: the user database. The password flow crosses the trust boundary from the internet into my server — that flow is where I focus." She walks STRIDE over that crossing flow and the process, writing each threat down:

```text
STRIDE walk — login password flow + service
S: attacker submits someone else's credentials / guesses them
T: request tampered in transit; SQL in the username field
R: a login (or failed attempt) leaves no record to investigate later
I: error response leaks whether the username exists / leaks the hash
D: automated flood of login attempts exhausts the service
E: a normal login path returns an admin session
```

She turns that walk into a prioritised threat table — the answer to "what can go wrong, and what will we do?":

```text
threat                         STRIDE  likelihood impact  mitigation
credential stuffing / guessing   S      high       high    rate limit + lockout + MFA
SQLi via username field          T      high       high    parameterised queries (W2)
no audit trail of logins         R      med        med     log attempts (success+fail), tamper-evident
username enumeration via errors  I      high       med     identical generic error + timing
login flood (DoS)                D      med        high    rate limit + captcha on abuse
privilege escalation at login    E      low        high    deny-by-default; role set server-side
```

"Now the design changes *before* it is built: parameterised queries, rate limiting and lockout, MFA, a uniform error message, audit logging, server-side roles. Every one of these is a five-minute design decision now and a painful retrofit later." For the spoofing threat she sketches an **attack tree** to make sure the mitigation actually covers the paths:

```text
Goal: log in as another user
├─ guess/stuff credentials      -> rate limit + lockout + MFA
├─ steal a session token        -> HttpOnly+Secure cookies, short TTL (W3)
└─ reset-password takeover       -> secure reset flow, verify ownership
```

She builds a second tree for the denial-of-service threat, to check the mitigations actually cover the realistic paths rather than one obvious one:

```text
Goal: deny login to legitimate users
├─ flood login endpoint        -> per-IP + per-account rate limit
├─ lock out a target's account -> lockout that slows the attacker, not the victim
└─ exhaust a downstream (DB)   -> timeouts, connection limits, circuit breaker
```

She makes one mitigation concrete — the authorization check must **fail closed**, denying access if the policy check errors, never defaulting to allow:

```python
def authorize(user, resource):
    try:
        return check_policy(user, resource)
    except Exception:
        return False          # fail CLOSED: deny on error, never default to allow
```

Finally she records the model so it is used, not filed:

```text
Threat model: KFL login  (v1, 2027-01-02, owner: Hawa)
- Diagram: see DFD above
- Threats + mitigations: see table above
- Accepted risks: none at high/med; revisit if feature scope grows
- Status: mitigations handed to implementation as requirements
```

"Four questions — what are we building, what can go wrong, what will we do, did we do a good job. STRIDE makes the second one thorough. The whole thing took an hour and changed the design for the better, before a line was written."

## Lab

You will threat-model a feature of the practice app.

1. **Draw it.** Pick a feature (login, or another with real data flows) and draw its data-flow diagram: external entities, processes, data stores, flows — and mark the trust boundaries.
2. **STRIDE-walk it.** For each element and each boundary-crossing flow, walk all six STRIDE categories and write down every plausible threat. Do not skip a category because nothing comes to mind immediately — that is exactly when the checklist earns its keep.
3. **Prioritise.** Rank the threats by likelihood × impact using the matrix.
4. **Mitigate.** For each threat worth addressing, decide a mitigation (or eliminate / transfer / accept-with-reason). Tie mitigations to controls you already know (parameterised queries, rate limiting, deny-by-default authz, audit logs).
5. **Record and review.** Write the model up (diagram, threat table, decisions, owner) and review it for completeness. Commit it. In your note, name one threat STRIDE surfaced that you would likely have missed without the checklist.

**Try it yourself:** before the full lab, take just the login password flow and write one threat for each of the six STRIDE letters. If you get stuck on, say, Repudiation, that is the category you were about to overlook — which is the whole reason the mnemonic exists.

## Common mistakes

- **Skipping the diagram.** Without a DFD you threat-model vibes, not the system. The boundaries on the diagram tell you where to look.
- **Brainstorming without a framework.** "What could go wrong?" unaided finds the threats you already feared and misses the rest. STRIDE makes it systematic.
- **Modeling only the happy path.** Threats live on the flows you would rather not think about — errors, edge cases, admin paths. Walk those too.
- **Listing threats, never mitigating.** A threat list that does not change the design is theatre. Each real threat needs a decision.
- **Doing it once, at the end.** Threat modeling is cheap at design time and expensive after. Do it before building, and revisit when the design changes.
- **Accepting risk silently.** "We decided not to address that" is fine — but only written down, with a reason, so it is a decision and not an oversight.

## Go deeper

STRIDE is the most common framework but not the only one. **DREAD** is an older scheme for *scoring* a threat's risk (Damage, Reproducibility, Exploitability, Affected users, Discoverability); it is useful as a prompt even though teams often prefer a simpler likelihood × impact. **PASTA** is a heavier, business-driven, seven-stage process for high-stakes systems. **LINDDUN** is STRIDE's equivalent for *privacy* threats (linkability, identifiability, and so on) — increasingly important as privacy regulation grows. You do not need all of them; STRIDE plus a risk matrix handles the large majority of application work, and the others are there when the context demands.

The payoff of a threat model is that each mitigation becomes an implementation *requirement* — the bridge from "what could go wrong" to "what the code must do":

```text
threat                   -> requirement handed to implementation
SQLi via username         -> all DB access via parameterised queries; no string-built SQL
credential stuffing       -> rate limit (5/min/account), lockout, MFA available
username enumeration       -> identical generic error + constant-time response
no audit trail            -> log success+fail with account, ip, timestamp (no secrets)
```

Privacy has its own version of STRIDE worth knowing: **LINDDUN**, which walks categories like linkability, identifiability, and non-repudiation-of-the-wrong-kind to surface *privacy* threats a security-only model misses:

```text
LINDDUN (privacy threat categories)
Linkability · Identifiability · Non-repudiation · Detectability ·
Disclosure of information · Unawareness · Non-compliance
```

**Attack trees** complement STRIDE by going deep on a single goal. Where STRIDE breadth-first asks "which categories apply to each element?", an attack tree takes one attacker goal ("log in as another user") and branches through every path to it, which is excellent for checking that a mitigation actually closes all the routes rather than just the obvious one. The two are natural partners: STRIDE to find the threats, attack trees to pressure-test the fixes.

The deepest value of threat modeling is cultural, not documentary. A team that threat-models routinely starts to *design* differently — engineers internalise the six questions and pre-empt the threats before the formal session, the way a writer who has learned to edit writes cleaner first drafts. The written model matters, but the habit of asking "what can go wrong, and where does untrusted data cross into trust?" is what actually raises the security of everything the team builds. That is why the practice is worth making routine rather than reserving for big launches.

Two practical questions often decide whether a threat model is any good: *when* you do it and *who* is in the room. The when is "as early as the design is concrete enough to draw, and again whenever it changes materially" — too early and there is nothing to model, too late and the cost of acting on what you find has already grown. The who is "the people who understand the system and at least one who thinks like an attacker" — the engineers who will build it know the data flows, and the adversarial voice keeps the group honest about what an attacker would actually try rather than what is convenient to defend. A threat model built by one person in isolation tends to inherit that person's blind spots; a short session with three or four people and a whiteboard routinely surfaces threats none of them would have found alone. The formality can be light — the value is in the structured conversation, not the document's polish.

It is also worth saying what threat modeling is *not*: it is not a guarantee, and it is not a substitute for the testing of earlier weeks. It finds the threats the group can imagine against the design as drawn; it will miss the implementation bug introduced later and the threat nobody thought of. That is fine — it is the cheapest layer, caught earliest, and the other layers (SAST, DAST, code review, pen testing) catch much of what it misses. The mistake is treating any single layer as complete. Threat modeling's particular gift is the architectural flaw — the missing trust boundary, the over-trusted input, the feature that should not exist — which no later layer catches well, because by then it is built.

## Check yourself

1. What are the four questions of threat modeling? **Answer:** What are we building? What can go wrong? What are we going to do about it? Did we do a good job?
2. What does each STRIDE letter stand for, and which property does it violate? **Answer:** Spoofing (authentication), Tampering (integrity), Repudiation (non-repudiation), Information disclosure (confidentiality), Denial of service (availability), Elevation of privilege (authorization).
3. Why do threats cluster on trust boundaries? **Answer:** A trust boundary is where data crosses from less-trusted to more-trusted; that is where an attacker's input meets your trust, so it is where most threats are realised.
4. You have found more threats than you can fix now. What do you do? **Answer:** Prioritise by likelihood × impact, then for each decide mitigate / eliminate / transfer / accept-with-a-written-reason.
5. Why use a checklist like STRIDE instead of just brainstorming? **Answer:** Unaided brainstorming finds the threats you already fear and misses whole categories; STRIDE forces you to consider all six, surfacing the ones you would overlook.

## Your variation

Take one element of your model and build a small attack tree for one attacker goal against it. Show at least three paths to the goal and the mitigation that closes each. Commit it with your threat model.

## Workplace note

Threat modeling is the highest-leverage security activity there is, because it works at design time, where fixes are nearly free and the most serious flaws — the architectural ones no scanner will ever catch — are still just lines on a whiteboard. An engineer who can draw a data-flow diagram, walk STRIDE over its boundaries, prioritise the threats honestly, and turn them into concrete design requirements is doing the part of application security that most distinguishes a senior practitioner from a junior one. It needs no tools and no budget — only the discipline to ask, systematically and early, what could go wrong. And it compounds: every threat model you build sharpens the instinct for where threats live, so that over time you start catching them in the first sketch, before a formal session is even needed. That instinct — seeing the trust boundary and the over-trusted input in any design put in front of you — is a large part of what "thinking like a security engineer" actually means, and this is the lesson that begins to build it.
