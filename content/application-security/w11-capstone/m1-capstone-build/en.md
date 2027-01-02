---
id: m1-capstone-build
lang: en
title: "Capstone part 1: threat model, remediate and secure an app"
minutes: 240
outcomes:
  - "Secure a whole application end to end."
  - "Threat model, remediate and test it."
  - "Produce evidence of its security."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Secure a whole application — this is the one that proves it

Every week of this course taught one piece: injection, authentication, access control, client-side, crypto, dependencies, testing, threat modeling, secure design, review, the lifecycle. The capstone is where you do *all of it*, to *one whole application*, and produce the evidence that it is secure. This is not a new skill — it is the integration of everything you already have, under one roof, on one real app.

Your job in part 1 is to take an application end to end: inventory it, threat-model it, find its vulnerabilities with the full testing regime, remediate every real finding, harden its design and configuration, and produce the evidence — the report, the tests, the posture — that shows the work is real. Part 2 (next lesson) is presenting and defending it. Together they are portfolio piece #23, the capstone: the single artifact you point to when someone asks whether you can actually secure an application.

## Before you begin

You need the tools from across the course — `bandit` (SAST), `pip-audit` (SCA), a secret scanner, a test runner, and a way to run the app for dynamic testing:

```bash
bandit --version && pip-audit --version && pytest --version
```

You should have the whole course behind you, because the capstone uses all of it. Choose a target application with real security surface: the practice app (KFL) if it has accumulated enough, a deliberately-vulnerable training app, or an app of your own with users, data, and authentication. Work on a branch; everything you produce — fixes, tests, threat model, report — is committed together as the capstone deliverable.

Set expectations honestly up front: securing a whole app is a substantial piece of work, and the goal is not perfection (nothing is perfectly secure) but a *complete, evidenced, honestly-scoped* security effort that a reviewer could trust. Think of this as the moment all the separate threads of the course are pulled into a single rope. You will not learn a new technique here; you will discover whether the techniques have become instincts — whether, faced with a whole unfamiliar application, you know where to look, what to check, how to fix what you find, and how to prove it. That is a different and harder thing than doing each step in isolation with a lesson guiding you, which is exactly why it is the capstone.

## Concept

Securing a whole application end to end is the integration of the course's practices into one sequence, applied to one system:

1. **Inventory & understand.** Map the app: its components, data flows, trust boundaries, the sensitive data it holds, its dependencies. You cannot secure what you have not mapped.
2. **Threat-model.** Walk STRIDE over the boundaries (W9); produce a prioritised threat list that tells you where to look hardest.
3. **Test comprehensively.** Run the full regime (W8): SAST, DAST, SCA, secret scanning, plus targeted manual testing of business logic. Collect every finding.
4. **Remediate.** Fix every real finding with the correct secure pattern (W2–W6), each fix proven and given a regression test (W8). Record accepted risks with reasons.
5. **Harden.** Apply secure-design principles and deployment hardening (W6, W9): secure defaults, least privilege, fail closed, TLS, injected secrets.
6. **Evidence.** Produce the artifacts that prove the work: the threat model, the findings register with dispositions, the passing security tests, and a security posture report with honest residual risk.

The thread that makes this a capstone rather than six separate exercises is that they compose: the threat model tells the testing where to focus; the testing feeds the findings register; the remediation closes the register and grows the test suite; the hardening prevents whole classes; and the evidence ties it all into something a third party can trust. The deliverable is not "I fixed some bugs" but "here is this application's security, demonstrated." A compact checklist keeps the whole effort on track:

```text
capstone checklist
[ ] app inventoried (components, data, trust boundaries, dependencies)
[ ] STRIDE threat model with prioritised threats
[ ] SAST + DAST + SCA + secret scan run; manual logic testing done
[ ] findings register: every finding has severity + disposition + evidence
[ ] every fix has a regression test; accepted risks dated with owners
[ ] hardening applied (deny-by-default, fail closed, TLS, least privilege)
[ ] security gates added to CI
[ ] posture report written with honest residual risk
[ ] everything committed together as the deliverable
```

| Capstone stage    | Uses         | Produces                                  |
|-------------------|--------------|-------------------------------------------|
| Inventory         | W6, W7       | Component + data + dependency map          |
| Threat model      | W9           | Prioritised STRIDE threat list             |
| Test              | W7, W8       | Full findings list (SAST/DAST/SCA/manual)  |
| Remediate         | W2–W6, W8    | Fixes + regression tests + accepted risks  |
| Harden            | W6, W9       | Secure defaults, least privilege, TLS      |
| Evidence          | W8, W10      | Threat model + findings register + report  |

| Finding disposition | Meaning                                  | Evidence required                  |
|---------------------|------------------------------------------|------------------------------------|
| Fixed               | Remediated with the secure pattern       | Diff + passing regression test     |
| Mitigated           | Risk reduced, not eliminated             | Control in place + residual note   |
| Accepted            | Knowingly not fixed now                  | Dated reason + owner + re-check     |
| False positive      | Not actually exploitable                 | Short justification                |

## Watch it done

Hawa runs the capstone on the KFL app. She works the stages in order, keeping evidence at each. **Inventory and threat model** first — she maps the app and walks STRIDE to know where to look:

```text
inventory: web app, login + sessions, user notes + shared folders, payments stub,
           SQLite store, deps in requirements.txt, secrets via env
trust boundaries: internet->app (requests), app->db, app->payment provider
top threats (STRIDE): IDOR on notes/folders, SQLi on search, weak session,
           vulnerable deps, secrets in config, no rate limit on login
```

**Test comprehensively** — the full regime, collecting every finding:

```bash
bandit -r app/ -q                 # SAST
pip-audit -r requirements.txt     # SCA
gitleaks detect --no-banner       # secrets
pytest tests/security/ -q         # security tests
# + manual testing of folder sharing and payment logic
```

She records everything in a **findings register** with a disposition for each:

```text
id  finding                         sev   disposition  evidence
F1  IDOR: any note readable by ID    High  fixed        +owner check, test_note_owner
F2  SQLi in /search                  High  fixed        parameterised, test_search_sqli
F3  MD5 used for password hashing    High  fixed        bcrypt, test_pw_hash
F4  jinja2 2.11.2 vulnerable dep      High  fixed        bumped 3.1.6, SCA clean
F5  DB password in config.py         High  fixed        moved to env; rotated; git history noted
F6  no rate limit on login           Med   fixed        limiter added, test_login_rate
F7  verbose errors leak stack trace   Med   fixed        generic error page
F8  folder share link never expires   Low   accepted     dated; TTL planned next sprint (owner)
```

**Remediate** — she fixes each real finding with the correct pattern and proves it. The IDOR and SQLi, for example:

```python
# F1: ownership enforced        # F2: parameterised
"...WHERE id=? AND owner=?"      "...WHERE body=?", (q,)
```

and every fix gets a regression test so it cannot return:

```python
def test_note_owner():  assert get_note(1, "bob") == []        # F1 stays fixed
def test_search_sqli(): assert search("x' OR '1'='1") == []    # F2 stays fixed
```

```text
pytest tests/security/ -q  ->  8 passed
pip-audit -r requirements.txt  ->  No known vulnerabilities found
```

She adds the **security gates to CI** so the app cannot silently regress after the capstone:

```yaml
# CI security gates (every PR)
- run: bandit -r app/ --severity-level high
- run: pip-audit -r requirements.txt --strict
- run: gitleaks detect --no-banner
- run: pytest tests/security/ -q
```

She keeps a **coverage matrix** so it is visible which vulnerability classes are tested and which are not — the honest map of what the evidence does and does not cover:

```text
coverage matrix
class              covered by                         gap?
injection          SAST + test_search_sqli            no
broken access      test_note_owner + authz middleware  no
broken auth        session tests + rate-limit test     no
crypto             bcrypt + no-MD5 test                no
dependencies       pip-audit gate                      no
secrets            gitleaks gate                       no
business logic     manual testing                      partial (no pen test)
```

**Harden** — she applies the design/deploy controls that prevent classes, not just instances:

```text
hardening applied
- authz deny-by-default across all handlers; fail closed on policy errors
- secure session cookies (Secure/HttpOnly/SameSite); short TTL
- TLS enforced + HSTS; verbose errors off in production
- secrets injected from env; least-privilege DB account
- SAST/SCA/secret/test gates added to CI (fail the build on new findings)
```

**Evidence** — she writes the posture report that ties it together, honest about what remains:

```text
KFL security posture (capstone, 2027-01-02, by: <you>)
- Scope: full app (auth, notes, folders, payments stub)
- Threat model: attached; top threats mitigated
- Findings: 8 total — 7 fixed (with regression tests), 1 accepted (F8, dated)
- Testing: SAST/SCA/secrets/security-tests green in CI; manual logic testing done
- Hardening: deny-by-default authz, fail-closed, TLS, injected secrets, least privilege
- Residual risk: F8 (share links don't expire) accepted to next sprint; no full
  external pen test yet; payment flow is a stub, not production-hardened
- Evidence: findings register, test suite, CI config, this report — all committed
```

"Everything the course taught, applied to one app, with evidence for every claim," she says. "Not 'trust me, it's secure' — here is the threat model, here are the findings and their fixes, here are the tests that keep them fixed, here is what I deliberately left and why. That is securing an application."

## Lab

You will secure a whole application end to end and produce the evidence. This is the capstone — budget real time for it.

1. **Inventory & threat-model.** Map the app (components, data flows, trust boundaries, sensitive data, dependencies) and walk STRIDE to produce a prioritised threat list.
2. **Test comprehensively.** Run SAST, DAST/dynamic probes, SCA, and secret scanning, plus manual testing of the business logic. Collect every finding.
3. **Build the findings register.** Record each finding with severity and a disposition (fixed / mitigated / accepted / false positive) and the evidence each requires.
4. **Remediate.** Fix every real finding with the correct secure pattern; prove each fix and add a regression test. Record accepted risks with dated reasons and owners.
5. **Harden & gate.** Apply secure-design and deployment hardening, and add the security gates to CI so the app stays secure.
6. **Evidence.** Write the security posture report — scope, threat model, findings with dispositions, testing, hardening, and honest residual risk — and commit everything together. This report plus the register, tests, and CI config is the capstone deliverable.

**Try it yourself:** before the full build, write the app's *one* worst-case security scenario — the breach that would hurt most — and trace which stage of the capstone (threat model, test, remediate, harden) is most responsible for preventing it. Starting from the worst case keeps the whole effort focused on what actually matters for this app.

## Common mistakes

- **Fixing without evidence.** "I secured it" with nothing to show is not a capstone. Every claim needs an artifact — a diff, a test, a clean scan.
- **Skipping the threat model.** Without it you test blind and miss the app-specific threats. The model focuses the whole effort.
- **No regression tests.** Fixes with no tests regress in the next refactor. Each fix gets a test that fails if the bug returns.
- **Hiding accepted risks.** A posture that claims everything is fixed is not credible. Name what you accepted, why, and when you will revisit.
- **Instance fixes, no hardening.** Fixing eight bugs without deny-by-default, fail-closed, and CI gates leaves the ninth to ship. Prevent classes, not just instances.
- **Boiling the ocean.** Trying to make the app perfect stalls the capstone. Scope honestly, secure thoroughly within scope, and state what is out of scope.

## Go deeper

The capstone mirrors a real **application security assessment** — the engagement a security engineer or consultant runs on an app: scope it, model it, test it, report findings with severities and remediation advice, and often re-test after fixes. The main difference is that here you both find *and* fix, where an external assessor usually only finds and advises. Doing both teaches you something an assessor-only role does not: how findings actually get closed, why some are harder to fix than to find, and how to leave the app measurably better rather than just documented. That full-loop experience is exactly what makes the capstone a strong portfolio piece. It is also the most honest possible preparation for the job, because it forces you to confront the parts of security work that the tidy weekly exercises smoothed over: findings that are tangled together, fixes that break other things, a threat you cannot fully close, a deadline that forces a prioritisation call. Meeting those on a whole app, once, under your own control, is how you learn that real security work is as much judgement and sequencing as it is technique — and that is precisely the lesson an employer is relieved to see you have already had.

The findings register is the professional heart of the deliverable, and it is worth getting right because it is the artifact others will actually use. A good register is not a pile of scanner output; it is a decision log — every finding has a severity, a disposition, an owner, and evidence, so anyone can see not just what was wrong but what was *done* about each thing and what was knowingly left. Auditors live in this document; so do the engineers who inherit the app. Learning to keep one that is honest and complete — including the uncomfortable "accepted" rows — is a large part of what separates security work that holds up from security work that merely looks busy.

Finally, the capstone is where the course's recurring theme lands hardest: security is demonstrated, not asserted. Anyone can say an app is secure; the capstone's whole structure — model, test, fix, prove, report — exists to replace that assertion with evidence a sceptic could check. When you can hand someone a threat model, a findings register with every row dispositioned, a green test suite that guards each fix, a CI config that keeps it green, and an honest residual-risk statement, you have not claimed the app is secure — you have shown your working. That is the standard professional application security is held to, and producing it once, completely, is the point of this capstone.

A word on mindset, because the capstone can feel daunting in a way the weekly labs did not. The instinct is to try to make the application *perfectly* secure, discover that you cannot, and freeze. Let that instinct go. No application is perfectly secure, and the professional goal is not perfection but a *thorough, evidenced, honestly-scoped* effort: you looked systematically, you fixed what you found, you hardened against classes, you tested to prove it, and you stated plainly what remains. An assessor judging your capstone — or a real security assessment judging a real app — is not asking "is this flawless?" but "was this competent, complete within its scope, and honest about its limits?" Aiming for that target is both achievable and exactly what the job requires; aiming for flawlessness is a way to never finish. Scope the work, do it well, document what is out of scope, and ship the evidence.

The other thing the capstone teaches, which the separate weeks could not, is *sequencing under finite time*. You will not have unlimited hours, so the order matters: threat-model first so you test where the risk is; fix the high-severity, high-exposure findings before the cosmetic ones; add the CI gates early so nothing you fix regresses while you work on the rest; and write the evidence as you go rather than reconstructing it at the end. Working in that order means that if you run short on time, what you have done is the *most important* work, fully evidenced — a far better outcome than a half-finished attempt to do everything at once. Prioritisation is itself a security skill, and the capstone is where you practise it on a whole system.

## Check yourself

1. What makes the capstone a capstone rather than six separate exercises? **Answer:** The stages compose — the threat model focuses the testing, the testing feeds the findings register, remediation closes it and grows the tests, hardening prevents classes, and the evidence ties it all into something a third party can trust.
2. What does each finding in the register need? **Answer:** A severity, a disposition (fixed / mitigated / accepted / false positive), an owner, and the evidence that disposition requires (a diff + test, a control, a dated reason, or a justification).
3. Why harden as well as fix individual findings? **Answer:** Fixing instances leaves the next one to ship; hardening (deny-by-default, fail-closed, CI gates) prevents whole classes, so new instances are caught or impossible.
4. Why must the report state residual risk? **Answer:** Nothing is perfectly secure; naming what was accepted or left out (with reasons) makes the posture honest and credible, and lets an owner decide about it.
5. Why is evidence central to the capstone? **Answer:** Security is demonstrated, not asserted — a threat model, dispositioned findings, passing tests, CI gates, and a residual-risk statement let a sceptic check the claim rather than trust it.

## Your variation

After completing the capstone, pick the single finding you are proudest of fixing and write a short "case study" of it: what it was, how you found it, how you fixed it, and the test and process change that keep it fixed. This becomes a standout page in your portfolio. Commit it with the capstone.

## Workplace note

The capstone is the artifact that answers "can you secure an application?" with evidence instead of a claim. It rehearses, end to end, what a security engineer actually does on a real app — scope, model, test, remediate, harden, and report — and it produces exactly the deliverables a team, a customer, or an auditor asks for. An engineer who can take a whole application from "we think it's okay" to a committed threat model, a fully-dispositioned findings register, a green security test suite guarded by CI, and an honest posture report has demonstrated the entire discipline at once. This is the piece of work that turns "I took a security course" into "here is an application I secured, and here is the proof."
