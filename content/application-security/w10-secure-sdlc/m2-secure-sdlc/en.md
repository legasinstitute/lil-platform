---
id: m2-secure-sdlc
lang: en
title: "The secure software development lifecycle"
minutes: 120
outcomes:
  - "Integrate security across the SDLC."
  - "Apply security at each phase."
  - "Make security everyone's job."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Security at every phase, not just the end

You now know a great deal of application security — injection, auth, access control, crypto, dependencies, testing, threat modeling, secure design, code review. This lesson is where it all connects. Security is not a phase you do before launch; it is a thread that runs through *every* phase of building software, from the first requirement to the thousandth day in production. The **secure software development lifecycle** (secure SDLC) is the name for weaving that thread deliberately.

Your job is to see how the individual practices from this whole course fit into the lifecycle — which belongs in requirements, which in design, which in coding, testing, deployment, and operations — and how security becomes *everyone's* job rather than a specialist's last-minute gate. By the end you will be able to map security activities to each phase and explain why the thread must run through all of them.

## Before you begin

You need no tools — this lesson is about process and where each practice fits. You should have the rest of the course in mind, because the secure SDLC is largely the act of placing the practices you have already learned at the right point in the lifecycle. Think of a feature the practice app might build, and imagine carrying it from idea to production; at each step, ask "what is the security activity here?"

A quick definition: the **SDLC** is the sequence of phases software moves through — requirements, design, implementation, testing, deployment, operations — whatever the methodology (waterfall, agile, continuous delivery). "Secure SDLC" simply means each phase has its security activities built in, rather than security being a single checkpoint bolted on at the end.

## Concept

The central idea is that security is **cheapest and most effective when spread across the lifecycle**, because each phase can prevent a different class of problem at the moment it is cheapest to prevent. Bolting security onto the end — one audit before launch — catches some bugs expensively and misses the architectural ones entirely, because by then they are built in. Spreading it out means each flaw is caught at the phase where fixing it is nearly free.

Here is where the course's practices live in the lifecycle:

| Phase           | Security activity                                   | From |
|-----------------|-----------------------------------------------------|------|
| Requirements    | Security & privacy requirements; abuse cases        | W9   |
| Design          | Threat modeling (STRIDE); secure-design principles  | W9   |
| Implementation  | Secure coding; secrets management; input validation | W2–6 |
| Code review     | Secure code review (human lens)                     | W10  |
| Testing         | SAST, DAST, SCA, security tests in CI               | W7–8 |
| Deployment      | Secure config, hardening, secrets injection, TLS    | W6   |
| Operations      | Monitoring, patching, dependency updates, IR        | W7   |

A second way to hold the phases is by the *question* each one answers and the artifact it produces:

| Phase          | The question it answers                  | Artifact it leaves behind        |
|----------------|------------------------------------------|----------------------------------|
| Requirements   | What must this protect, against whom?    | Security requirements + abuse cases |
| Design         | How could this design be attacked?       | Threat model + mitigations       |
| Implementation | Is the code following our secure norms?  | Code meeting the coding standard |
| Code review    | What did the tools and the author miss?  | Reviewed, approved change        |
| Testing        | Do the controls actually hold?           | Green security gates in CI       |
| Deployment     | Is it shipped with a safe configuration? | Hardened, secret-injected deploy |
| Operations     | Is it still safe as the world changes?   | Monitoring, patches, IR plan     |

**Requirements.** Security is a requirement like any other. Before building, state what the feature must protect and against whom, and write **abuse cases** ("an attacker tries to reset another user's password") alongside the normal user stories. A requirement written now is free; a requirement discovered in production is an incident. Abuse cases are just user stories with a hostile actor:

```text
user story:  "As a user, I can reset my password via an emailed link."
abuse cases: "As an attacker, I try to reset SOMEONE ELSE'S password."
             "As an attacker, I guess/enumerate reset tokens."
             "As an attacker, I reuse an old reset link."
-> each abuse case becomes a security requirement the design must answer.
```

**Design.** This is where W9 lives: threat-model the design and shape it with secure-design principles. The architectural flaws caught here are the ones no later phase catches well.

**Implementation.** Secure coding — parameterised queries, output encoding, no hardcoded secrets, input validation, fail-closed error handling. A **secure coding standard** (a short, shared document of the team's rules) turns "remember to be careful" into a checkable norm.

**Code review.** The human lens from W10.1, on every change.

**Testing.** The automated pipeline from W8 plus the dependency audit from W7, gating on real issues.

**Deployment.** Ship with secure configuration. The deploy-time checklist is short but decisive — most of the easy wins and easy losses live here:

```text
deployment hardening
[ ] TLS enforced (HTTP -> HTTPS, HSTS)      [ ] debug / verbose errors OFF
[ ] secrets injected from the vault          [ ] service account least-privilege
[ ] security headers set (CSP, etc.)         [ ] default/admin credentials changed
```

**Operations.** Software is not done at launch. Monitor for attacks, patch promptly, keep dependencies current (W7), and have an incident-response plan for when something gets through — because something eventually will.

**Operations** has its own rhythm, because threats and dependencies keep changing after launch:

```text
operations cadence
daily/continuous : monitor logs & alerts for attack patterns
weekly           : review + merge dependency-update (SCA) PRs
on advisory      : assess exposure, patch promptly
always ready     : incident-response plan (detect -> contain -> eradicate -> recover -> learn)
```

Running through all of this is one cultural truth: **security is everyone's job.** A lifecycle where only the security team thinks about security does not scale — there are always more developers than security specialists. The scalable model spreads the work:

```text
who does what
- every engineer: secure coding, threat-thinking, reviewing for security
- security champions: volunteers on each team who carry extra security context
- security team: sets standards, builds tooling, handles the hard/novel cases, trains
- everyone: "security is a feature", not a gate someone else owns
```

## Watch it done

Hawa maps the KFL "shared folders" feature through the lifecycle, placing a security activity at each phase so nothing is left to the end:

```text
Requirements
  - security requirement: a user may only access folders shared WITH them
  - abuse cases: attacker enumerates folder IDs; ex-collaborator retains access
Design
  - threat model the sharing flow (STRIDE); trust boundary at the share link
  - secure design: deny-by-default access; links expire; least privilege
Implementation
  - parameterised queries; per-object authorization on every folder access
  - no secrets in code; validate the share token; fail closed
Code review
  - reviewer checks ownership enforcement on every folder handler
Testing
  - SAST + SCA on every PR; security tests for the access rules; DAST nightly
Deployment
  - TLS enforced; secrets injected; service account limited to the folders table
Operations
  - monitor for ID-enumeration patterns; patch deps; IR plan for a leak
```

"Every phase has a job," she says. "The access-control requirement is stated up front, threat-modeled in design, built with per-object checks, verified in review and tests, deployed with least privilege, and watched in production. No single gate carries the whole weight — and the architectural decision (deny-by-default sharing) was made in design, where it was free." She writes the team's **secure coding standard** so implementation is consistent:

```text
KFL secure coding standard (excerpt)
1. All DB access uses parameterised queries. No string-built SQL, ever.
2. Every handler that touches a user-owned object checks ownership/role.
3. No secrets in code or config. Inject from the secrets manager.
4. Encode all output by context. Validate all input (type, length, format).
5. Security decisions fail closed (deny on error).
6. New/updated dependencies pass the SCA gate before merge.
```

She adds a lightweight **per-feature security checklist** so the lifecycle activities actually happen rather than being remembered:

```text
per-feature security gate (definition of done)
[ ] security requirements + abuse cases written
[ ] design threat-modeled if it crosses a trust boundary
[ ] secure coding standard followed; reviewed for security
[ ] SAST/SCA/security tests green in CI
[ ] deploy config reviewed (TLS, secrets, least privilege)
[ ] operational monitoring / alerting in place
```

She sketches the **security-champion model** that makes "everyone's job" workable in practice:

```text
security champions
- one volunteer engineer per team, given extra security training + time
- first point of contact for security questions on that team
- reviews their team's higher-risk changes; triages scanner findings
- bridges to the central security team for hard/novel cases
why: scales scarce security expertise across many teams without a gatekeeper
```

And she states one security requirement in the form the requirements phase should produce — testable, not vague:

```text
security requirement (good): "A user can access a folder only if it is
shared with them; access attempts on non-shared folders return 403 and
are logged." (testable, ties to an abuse case)
vs (bad): "Sharing should be secure."  (untestable, nothing to build or check)
```

"With this, security is not a person you wait for at the end — it is a set of small activities each phase already owns. The specialist sets the standard and handles the hard cases; the team does the routine security work as part of doing the work at all. That is a secure SDLC."

## Lab

You will map a feature through a secure SDLC.

1. **Pick a feature.** Choose a practice-app feature with real security weight (sharing, payments, admin, data export).
2. **Place the activities.** For each phase — requirements, design, implementation, review, testing, deployment, operations — write the specific security activity that belongs there for this feature, citing the course week it comes from.
3. **Write a secure coding standard.** Draft a short (6–10 rule) secure coding standard for the team, in your own words, covering the implementation-phase norms.
4. **Write a per-feature gate.** Draft a "definition of done" security checklist that makes the lifecycle activities concrete and checkable.
5. **Assign ownership.** Say who does what — engineers, security champions, security team — and commit it all. In your note, explain why spreading security across phases is cheaper and more effective than a single pre-launch audit.

**Try it yourself:** take one bug you fixed earlier in the course and ask: at which phase could it have been *prevented* most cheaply? Tracing a real bug back to the earliest phase that would have stopped it is the clearest way to feel why the lifecycle thread matters.

## Common mistakes

- **Security as a final gate.** One audit before launch catches bugs expensively and misses architectural flaws entirely. Spread the activities across phases.
- **Skipping the early phases.** Requirements and design are where the cheapest, highest-impact security happens; teams that start security at "testing" have already baked in the worst flaws.
- **Only the security team does security.** This does not scale — developers always outnumber specialists. Make routine security work part of every engineer's job.
- **No written standard.** "Be careful" is not a standard. A short, shared secure-coding document turns care into a checkable norm.
- **Forgetting operations.** Software is not done at launch; unpatched dependencies and unmonitored attacks undo all the earlier work. Security continues in production.
- **A checklist nobody uses.** A definition-of-done that is not enforced is decoration. Tie it to the actual merge/release process.

## Go deeper

Several mature frameworks formalise the secure SDLC, and it is worth knowing they exist even if you never adopt one wholesale. **Microsoft's SDL** was the influential early model that proved baking security into every phase measurably reduced vulnerabilities. **OWASP SAMM** and **BSIMM** are *maturity models* — they help an organisation assess how developed its security practices are and plan improvements. **NIST's SSDF** (Secure Software Development Framework) is a government-backed set of practices increasingly referenced in procurement and regulation. You do not need to memorise them; you need to recognise that the lifecycle approach you are learning is the distilled common core of all of them. Maturity models in particular describe a rough progression teams move through:

```text
secure-SDLC maturity (rough progression)
level 0  ad hoc: security only when something breaks
level 1  reactive: a pre-launch audit; some scanning
level 2  integrated: security activities at each phase; CI gates
level 3  cultural: security is everyone's job; champions; measured + improving
```

The cost argument deserves to be made precisely, because it is the whole justification. Study after study finds that the cost to fix a defect rises by roughly an order of magnitude at each phase it survives: cheapest in requirements/design, more in implementation, more again in testing, and most of all in production, where a security defect can mean a breach with legal and reputational cost on top of the engineering fix. Spreading security across the lifecycle is not process for its own sake; it is placing each catch at the phase where it is cheapest, which is the single most cost-effective thing a software organisation can do about security.

```text
relative cost to fix the same defect, by phase it's caught (illustrative)
requirements/design   ~1x      (change a sentence)
implementation        ~5x      (change some code)
testing               ~10x     (code + re-test)
production            ~30x+    (incident + fix + migration + reputation)
```

The named frameworks map onto the same lifecycle you have learned, so recognising the mapping is enough:

```text
framework      emphasis
Microsoft SDL  the original phase-by-phase practices
OWASP SAMM     self-assess + improve your maturity
BSIMM          benchmark against what other firms actually do
NIST SSDF      a practice checklist referenced in US procurement/regulation
```

The hardest and most important part is the cultural shift from "security is their job" to "security is everyone's job." It is hard because it asks every engineer to carry a little security context, and it is important because no security team is large enough to review every line and attend every design. The mechanisms that make it work — a clear standard, security champions embedded in teams, good tooling that makes the secure path the easy path, blameless handling of the bugs that slip through, and training that builds the instinct — are what turn a secure SDLC from a document into how a team actually builds. The practices in this course are the *what*; the culture is the *how it sticks*.

A practical caution: the secure SDLC is a thread to weave, not a gate to stack. Teams new to it sometimes over-correct, adding so much mandatory security ceremony to every change that the process grinds and developers start routing around it — which leaves them less secure than a lighter process everyone actually follows. The art is proportionality: a one-line copy fix does not need a threat model; a new payments flow does. Scale the activities to the risk of the change, make the routine cases fast and the high-stakes cases thorough, and keep the whole thing light enough that it is followed rather than resented. A secure SDLC that developers experience as help — faster feedback, fewer production fires, clear standards that remove guesswork — survives; one they experience as a tax gets quietly abandoned, and then none of it protects anyone.

The other thing to internalise is that the lifecycle is not really sequential in modern practice. In continuous delivery a team may move a change from idea to production in a day, cycling through all the "phases" in miniature, many times a week. The secure SDLC adapts cleanly to this: the activities do not have to happen in big formal stages, only at the right *moments* — the security requirement when the work is scoped, the threat-thinking when the design is sketched, the standards while coding, the gates in CI, the monitoring in production. Whether those moments are spread across a six-month waterfall or compressed into an afternoon's pull request, the thread is the same. What matters is that each kind of security thinking happens at the point where it is cheap and effective, not that there is a heavyweight phase with a document and a sign-off. That flexibility is why the lifecycle view has outlasted the methodologies it was first written for, and why it will outlast whatever replaces them next.

## Check yourself

1. Why is security cheapest when spread across the lifecycle? **Answer:** The cost to fix a defect rises sharply at each phase it survives; placing a catch at the earliest phase that can prevent it (often requirements/design) fixes it when it is nearly free.
2. Which security activity belongs in the design phase, and why there? **Answer:** Threat modeling and secure-design principles (W9) — because architectural flaws are nearly free to fix at design time and nearly impossible to fix well once built.
3. What does a secure coding standard give a team? **Answer:** It turns "be careful" into a short, shared, checkable set of rules, making secure implementation consistent rather than dependent on each developer's memory.
4. Why can't security be only the security team's job? **Answer:** Developers vastly outnumber security specialists; a model where only specialists do security does not scale. Routine security work must be part of every engineer's job.
5. Why does the lifecycle include operations, not end at deployment? **Answer:** Software keeps running; new vulnerabilities in dependencies appear, attacks occur, and something eventually gets through — so monitoring, patching, and incident response are ongoing security work.

## Your variation

Take the feature you mapped and identify the *one* phase where, if you could only invest in security at a single phase, you would get the most protection for this feature — and justify it. Commit it with your lifecycle map.

## Workplace note

Understanding the secure SDLC is what turns a collection of security skills into a way of building software. An engineer who knows not just *how* to prevent injection or threat-model a design but *where in the lifecycle* each activity belongs — and who helps make security a shared, everyday responsibility rather than a specialist's gate — is operating at the level teams promote and organisations depend on. The lifecycle view is also exactly how security leaders and auditors think, so being able to place any practice in its phase, and argue the cost case for doing so, is a fluency that pays off in design discussions, reviews, and interviews alike. This lesson is where everything else in the course becomes a system. Once you can see the whole lifecycle, every individual skill you learned stops being an isolated trick and becomes a move you make at a known moment, for a known reason, as part of a process that produces secure software on purpose rather than by luck.
