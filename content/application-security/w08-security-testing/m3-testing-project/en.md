---
id: m3-testing-project
lang: en
title: "Project: a security testing regime for an app"
minutes: 150
outcomes:
  - "Build a complete security testing regime."
  - "Combine automated and manual testing."
  - "Document coverage and gaps."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Give the app a security testing regime

Individual tools are not a strategy. A SAST run here, a dependency audit there, a manual poke before release — done ad hoc, they leave gaps nobody can see, and "is this app tested for security?" gets the worst possible answer: "sort of, in places." This week's project fixes that. You will give a practice app a **security testing regime**: the automated layers from this week and last, combined with focused manual testing, all running continuously, with the coverage and — just as important — the **gaps** written down.

You will combine SAST, DAST, SCA, secret scanning, security regression tests, and manual testing into one documented regime, and produce portfolio piece #20: a complete, honest picture of how an app is tested for security and where it is not. Think of it as the difference between owning a box of tools and running a workshop: the tools matter, but what a client pays for is the confidence that the workshop produces sound work every time and openly knows the jobs it cannot yet take on. The regime you build here is that confidence, made concrete and inspectable.

This is the capstone of the security-testing week, and it is where the individual skills stop being exercises and become a way of working. Up to now you have learned each tool in isolation: how SAST reads code, how DAST attacks a running app, how SCA audits dependencies, how a gate works. The regime is the act of deciding, for one real app, how all of those fit together — what runs when, what blocks a merge, what a human checks by hand, and what nobody is checking at all. That last category is the one most teams never write down, and it is the one that turns a vague "we do security testing" into an honest, defensible account of the app's actual security posture.

## Before you begin

You need this week's and last week's tools — `bandit` (SAST), `pip-audit` (SCA), a way to run the app for dynamic testing, and a test runner (`pytest`):

```bash
bandit --version && pip-audit --version && pytest --version
```

You should have completed W8.1 (SAST/DAST), W8.2 (security testing in CI), and W7 (the dependency work), because this project assembles all of them. Work on a branch; you will commit the test configuration, the CI wiring, the security tests, and a coverage document together.

## Concept

A security testing regime is the set of testing layers an app runs, how they fit together, and an honest account of what they cover and what they do not. Its parts are the ones you already know, now assembled deliberately:

- **SAST** — static analysis of the code (weak crypto, injection-prone calls, unsafe patterns).
- **DAST** — dynamic testing of the running app (real injection, auth, config issues).
- **SCA** — dependency vulnerability auditing (W7).
- **Secret scanning** — catching committed credentials.
- **Security regression tests** — targeted tests that encode "this specific vulnerability must stay fixed," so a fix never silently regresses.
- **Manual testing** — human review and exploratory testing for the logic and abuse-case flaws automation cannot reach.

Two principles turn this list into a regime rather than a pile of tools.

**Automated and manual are complementary.** Automation is fast, repeatable, and tireless, but it finds known *patterns*; it cannot reason about your app's *business logic* — that a user can reach another tenant's invoice by changing a number, that a discount can be applied twice, that a multi-step flow can be completed out of order. Those are the bugs that hurt most, and a human finds them. The regime uses automation for breadth and coverage-that-never-sleeps, and manual testing for the judgement automation lacks.

**Coverage and gaps, honestly documented.** The most valuable part of the regime is the part that says what it does *not* cover. Every regime has gaps — untested components, classes of bug no tool in the set catches, areas only a full penetration test would reach. Writing them down turns an unknown risk into a known, owned one that someone can decide about. A regime that claims to cover everything is lying; a regime that names its gaps is trustworthy.

| Layer                | Catches                                   | Runs                  | Misses                              |
|----------------------|-------------------------------------------|-----------------------|-------------------------------------|
| SAST                 | Code-level patterns (crypto, injection)   | Every PR              | Runtime/config; logic bugs          |
| DAST                 | Real exploitable runtime issues           | Nightly / pre-release | Unreached paths; source-level detail|
| SCA                  | Known-vulnerable dependencies             | Every PR              | Zero-days; your own code            |
| Secret scanning      | Committed credentials                     | Every PR              | Secrets stored elsewhere            |
| Security regression  | Re-introduction of fixed bugs             | Every PR              | Bugs never yet found                |
| Manual / exploratory | Business-logic & abuse-case flaws         | Periodically          | Breadth; repeatability              |

| Coverage doc records | Example                                    |
|----------------------|--------------------------------------------|
| What is covered      | "OWASP Top 10 injection, authn, crypto via SAST+tests" |
| How / which tool     | "bandit PR gate; pip-audit; ZAP nightly"   |
| Known gaps           | "No logic-flaw testing on the billing flow" |
| Gap owner / plan     | "Pen test of billing booked Q2; owner: Hawa" |

## Watch it done

Hawa assembles the regime for the practice app. She has the automated layers from this week's pipeline already; she confirms each is wired and gating:

```yaml
# the automated regime, on every PR (from W8.2)
- run: bandit -r app/ --baseline .bandit-baseline.json --severity-level high   # SAST
- run: pip-audit -r requirements.txt --strict                                  # SCA
- run: gitleaks detect --no-banner                                             # secret scan
- run: pytest tests/security/ -q                                               # security regression
```

The secret scan runs alongside them, fast and absolute:

```yaml
- run: gitleaks detect --no-banner --redact     # committed-secret scan
```

Then she strengthens the **security regression** layer, because it is the one that encodes the team's hard-won lessons. For every vulnerability the app has ever had fixed, she writes a test that fails if it comes back:

```python
# tests/security/test_regressions.py — each test locks in a past fix
def test_idor_blocked(client, other_users_invoice_id):
    r = client.get(f"/invoice/{other_users_invoice_id}")   # try another tenant's record
    assert r.status_code in (403, 404)                     # must be denied (W4)

def test_login_is_rate_limited(client):
    for _ in range(20):
        client.post("/login", data={"u": "x", "p": "wrong"})
    r = client.post("/login", data={"u": "x", "p": "wrong"})
    assert r.status_code == 429                             # throttled, not open (W3)
```

She runs them to confirm every past fix still holds:

```bash
python3 -m pytest tests/security/ -q
```

```text
..                                                                       [100%]
2 passed in 0.01s
```

"These are the bugs we already paid for once," she says. "A regression test means we never pay for the same one twice. Automation now covers injection, crypto, dependencies, secrets, and our specific past bugs — on every change."

Now the part automation cannot do. She books focused **manual testing** on the app's business logic, because no scanner understands what the app is *for*:

```text
Manual test plan (this release)
- Billing flow: can a user apply a discount twice? reach another tenant's invoice?
                complete checkout steps out of order?
- Role changes: does lowering a user's role revoke access immediately?
- Abuse cases:  what happens at quantity = -1, 0, 2_000_000?
```

She carries out the plan and records what the human testing actually found — the results are part of the regime's evidence, not a throwaway:

```text
Manual test results (this release)
- Discount applied twice: BLOCKED (server rejects second application) — pass
- Other tenant's invoice by ID: VULNERABLE — /invoice/{id} missing owner check — FILED as bug
- Checkout steps out of order: BLOCKED (state machine enforces order) — pass
- quantity = -1: VULNERABLE — negative quantity credits the account — FILED as bug
```

"Two real logic bugs that no scanner in our set would ever have found — an access-control gap and a negative-quantity abuse — both caught by a human following the flows. A scanner will never find 'the discount can be applied twice' or 'a negative quantity credits the account'; that is logic, and it takes a person who understands the domain. So the regime reserves human time for exactly the flaws automation misses, and each bug it finds becomes a new regression test so it stays fixed." Finally she writes the coverage document, gaps included:

```text
Security testing coverage (practice app)
- Covered (automated, every PR): injection, weak crypto, hardcoded secrets (SAST);
  known-vulnerable deps (SCA); committed secrets (secret scan); known past bugs (regression)
- Covered (scheduled): dynamic injection/auth/config probes (DAST, nightly)
- Covered (manual, per release): billing & role logic, abuse cases (test plan above)
- GAPS: no automated business-logic testing; no full external pen test yet;
        mobile client untested; third-party webhook handler covered only by SAST
- Gap plan: external pen test of billing booked Q2 (owner: Hawa); webhook DAST coverage next sprint
```

She keeps the coverage map itself close to the code, as a simple file anyone can read and the team updates each release:

```text
# SECURITY-TESTING.md (committed with the app)
layer             tool/how                 runs         owner
SAST              bandit (High gate)       every PR     platform
SCA               pip-audit --strict       every PR     platform
secrets           gitleaks                 every PR     platform
regression tests  pytest tests/security/   every PR     platform
DAST              OWASP ZAP baseline        nightly      platform
manual/logic      test plan per release    per release  Hawa
GAPS              billing logic (pen test Q2); mobile client (none yet)
```

"Automated breadth on every change, human judgement where automation is blind, and a written, honest map of what we cover and what we do not. That is a regime — not a pile of scans, but a strategy someone can inspect and trust."

## Lab

You will build and document the complete regime for the practice app. Assemble the layers, add what is missing, and write the coverage honestly.

1. **Automated layers.** Confirm SAST, SCA, secret scanning, and security tests run and gate on every PR (from W8.2). Add any that are missing.
2. **Security regression tests.** For every known past vulnerability in the app (or the ones you fixed in earlier weeks — injection, auth, IDOR, XSS/CSRF, crypto), write a test that fails if it regresses. Put them in `tests/security/`.
3. **Dynamic testing.** Ensure dynamic testing (DAST tool or scripted probes) runs against a running build on a schedule.
4. **Manual testing.** Write a focused manual test plan for the app's business logic and abuse cases — the flaws automation cannot find — and carry out at least part of it, recording results.
5. **Document coverage and gaps.** Write the coverage document: what each layer covers, when it runs, and — most importantly — the honest gaps, each with an owner and a plan. Commit the tests, CI wiring, manual plan, and coverage doc together. In your note, explain why automated and manual testing are complementary, with one example of a bug only a human would find.

**Try it yourself:** before building, write down one security bug in the practice app that *no* tool from this week would catch — a business-logic or abuse-case flaw. That single example is the reason the regime includes manual testing, and it will anchor your whole coverage document.

## Common mistakes

- **Tools without a strategy.** Running scans ad hoc leaves invisible gaps. A regime is the deliberate combination plus a written coverage map.
- **Automation only.** Scanners never find business-logic flaws — the bugs that often hurt most. Reserve human time for exactly those.
- **Claiming full coverage.** Every regime has gaps; a doc that hides them is worse than none. Name the gaps and own them.
- **Regression tests for nothing.** Security tests that do not encode a real past or threatened bug are busywork. Each should lock in a specific fix.
- **Gaps with no owner.** A gap nobody owns is a gap nobody closes. Assign an owner and a plan to each.
- **A regime that never changes.** New features add new surface. Revisit coverage as the app grows, or the map goes stale.

## Go deeper

The layered structure of a regime is an instance of **defence in depth** applied to *testing*: no single layer is trusted to catch everything, so they are stacked to overlap, and a bug that slips past one is likely caught by another. SAST misses runtime issues that DAST catches; DAST misses the exact line that SAST pinpoints; both miss the logic flaw a human finds; the human misses the dependency CVE that SCA flags. The overlap is the point — and the documented gaps are where even the stacked layers do not reach. Picture the layers as a stack each attack must pass through:

```text
attack / bad change
  ├─ SAST gate (PR) ........ catches code-level patterns
  ├─ SCA gate (PR) ......... catches vulnerable dependencies
  ├─ secret scan (PR) ...... catches committed credentials
  ├─ regression tests (PR) . catches re-introduced past bugs
  ├─ DAST (nightly) ........ catches real runtime exploits
  └─ manual review ......... catches business-logic abuse
        ↓ anything past all of these = a documented GAP
```

When a new logic bug is found — by manual testing or in the wild — the regime's response is to fix it *and* add a regression test, so the stack grows a new layer exactly where it was thin:

```python
# the negative-quantity abuse found in manual testing, now locked in
def test_negative_quantity_rejected(client):
    r = client.post("/cart", data={"item": "x", "qty": -1})
    assert r.status_code == 400                 # must reject, never credit the account
```

That feedback loop — find, fix, encode as a test — is how a regime gets stronger over time instead of merely staying still.

Business-logic vulnerabilities deserve special respect because they are simultaneously the most damaging and the least automatable. They do not look like bugs to a scanner — every individual request is well-formed and authorised; it is the *sequence* or the *context* that is abusive. Reaching another user's data by incrementing an ID, replaying a valid request, or completing a paid flow without paying are all "correct" code doing the wrong thing. Finding them requires understanding what the application is *for*, which is why this is where skilled human testing and, eventually, professional penetration testing earn their cost.

Finally, the coverage document is the regime's most portable artifact. When a customer's security team, an auditor, or a new engineer asks "how is this app tested for security?", the honest, specific answer — these layers, running here, covering this, with these named gaps and plans — is worth more than any single clean scan. It demonstrates not that the app is perfectly secure (nothing is) but that its security is *understood and managed*, which is the real bar a mature organisation is judged against.

## Check yourself

1. Why are automated and manual testing complementary? **Answer:** Automation gives fast, repeatable, broad coverage of known patterns; humans find business-logic and abuse-case flaws automation cannot reason about. Each catches what the other misses.
2. Give an example of a bug no scanner would find. **Answer:** A business-logic flaw such as applying a discount twice, reaching another tenant's record by changing an ID, or completing a paid flow out of order — each request is well-formed, so only a human who understands the app spots the abuse.
3. Why document the gaps, not just the coverage? **Answer:** Every regime has gaps; writing them down turns an invisible risk into a known, owned one someone can plan to close. Hiding gaps is worse than having them.
4. What does a security regression test encode? **Answer:** That a specific, previously-fixed (or threatened) vulnerability stays fixed — it fails if the bug is reintroduced, so you never pay for the same flaw twice.
5. Why is a layered regime a form of defence in depth? **Answer:** No single layer catches everything, so the layers overlap; a bug that slips past one is likely caught by another, and the documented gaps mark where even the stack does not reach.

## Your variation

Add a "next bug we'd miss" entry to your coverage document: name one realistic vulnerability your current regime would *not* catch, say which layer would need to change to catch it, and who would own that. Commit it with the regime.

## Workplace note

A documented security testing regime — automated layers gating every change, dynamic testing on a schedule, regression tests locking in past fixes, manual testing for logic flaws, and an honest map of coverage and gaps — is exactly what a mature engineering organisation means by "we test for security," and exactly what a customer questionnaire or auditor is really asking about. The rare and valuable skill is not running any one tool; it is assembling them into a strategy, knowing what each can and cannot find, reserving scarce human attention for the flaws only humans catch, and being honest about the gaps. This project is the one that shows you can answer "how is this app tested for security?" with a real, inspectable regime instead of a shrug.

It is worth ending the week on what the regime is ultimately *for*. Security is not a state you reach and then possess; it is a property you have to keep re-establishing as the app changes, as new attacks appear, and as people come and go from the team. A one-time audit captures a moment; a regime captures a *practice* — the standing arrangement of tools, gates, tests, human review, and written coverage that keeps answering the security question long after any single person stops paying attention. That durability is the whole point, and it is why the deliverable here is not a clean scan but a documented system. When you can hand someone that system and say "this is how we know, on every change and every release, whether this app is getting more or less secure — and here, precisely, is what it does not yet cover," you are no longer someone who *uses* security tools. You are someone who can make an application's security *knowable and managed*, which is the bar a serious organisation actually hires for.
