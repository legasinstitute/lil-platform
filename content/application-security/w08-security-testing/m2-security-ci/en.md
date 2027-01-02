---
id: m2-security-ci
lang: en
title: "Security testing in the pipeline"
minutes: 150
outcomes:
  - "Add security testing to CI."
  - "Gate on real issues."
  - "Make security continuous."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Make security testing happen by itself

A security scan you run by hand, now and then, when you remember, protects almost nothing — because the code that breaks us is the code merged on a busy Thursday when nobody ran the scan. The fix is to make security testing part of the pipeline: run it automatically on every change, fail the build on real problems, and let it happen whether or not anyone is paying attention.

Your job is to take the tools from last lesson — SAST, DAST, the dependency audit from W7, secret scanning — and wire them into CI so they run continuously and **gate** on issues that matter, without drowning the team in noise. By the end you will have a practice app whose pipeline tests its own security on every commit.

## Before you begin

You need the tools from this week and last: `bandit` (SAST), `pip-audit` (SCA), and the ability to run the app's test suite. Confirm:

```bash
bandit --version && pip-audit --version
```

You should understand what a CI pipeline is — a set of checks that run automatically on each push or pull request and can pass or fail the build — and be able to read a workflow file. You do not need a specific CI provider; the YAML here is illustrative and the ideas transfer to any of them. This lesson builds directly on W8.1 (what the tools find) and W7 (the dependency audit), and it mirrors this platform's own CI, which already runs content, security, and build checks on every change.

## Concept

"Security testing in the pipeline" means two things: the checks run **automatically and continuously**, and they **gate** — a real problem fails the build so it cannot merge. The guiding idea is **shift left**: move security checks as early as possible, to the commit and the pull request, where a fix is cheapest and the author still has the change in their head. A bug caught by CI on a pull request costs minutes; the same bug caught in production costs an incident.

A security pipeline usually runs four automated layers, each from earlier lessons:

- **SAST** over the changed code (fast — runs on every PR).
- **SCA** — the dependency audit (fast — runs on every PR).
- **Secret scanning** — catch committed credentials (fast — runs on every PR).
- **DAST** against a deployed build (slower — often runs nightly or before release, not on every PR).

The hard part is not running them; it is **gating well**. Gate too loosely and real bugs merge; gate too tightly and the pipeline screams on every pull request until the team learns to click past it — at which point the gate is theatre. Three rules keep a gate trusted:

**Gate on severity.** Fail the build on High (and usually Medium) severity findings; report Low ones without failing. A broken build should mean "something real is here."

**Gate on *new*, not pre-existing.** A brand-new pipeline on an old app may surface hundreds of historical findings. Failing every build on all of them stops all work. Instead, take a **baseline** of what exists today and fail only on findings *introduced by this change* — so the codebase cannot get worse while you burn down the backlog separately.

**Make suppressions explicit and reviewed.** A suppression is a decision; it lives in a file, with a reason and a date, and it goes through code review like any change. Silent tuning is how a gate quietly stops protecting anything.

| Stage / trigger        | Checks that run                        | Why here                                   |
|------------------------|----------------------------------------|--------------------------------------------|
| On every pull request  | SAST, SCA, secret scan, security tests | Fast; fix while the change is fresh        |
| On merge to main       | The above + build the deployable       | Confirm the integrated result is clean     |
| Nightly / pre-release  | DAST against a running build           | Slower; needs a deployed instance          |
| Quarterly              | Deeper review, tool-rule tuning        | Catch what automation cannot               |

| Finding type           | Build result                           | Required action                            |
|------------------------|----------------------------------------|--------------------------------------------|
| New High severity      | Fail — block the merge                 | Fix, or suppress with a reviewed reason    |
| New Medium severity    | Fail (usually)                         | Fix, or suppress with a reviewed reason    |
| New Low severity       | Report — do not block                  | Track in backlog                           |
| Pre-existing (baseline)| Report — do not block                  | Burn down on a schedule                    |
| Committed secret       | Fail — always block                    | Rotate the secret, then remove it          |
| Known-vulnerable dep   | Fail (SCA `--strict`)                  | Update to fix version (W7)                 |

## Watch it done

Hawa adds a security stage to the practice app's pipeline. She starts with the fast checks that belong on every pull request — SAST, the dependency audit, and the security tests — and configures each to fail only on real severity:

```yaml
# CI: security checks on every pull request (illustrative)
security:
  steps:
    - run: bandit -r app/ --severity-level high        # SAST: fail on High only
    - run: pip-audit -r requirements.txt --strict      # SCA: fail on known-vulnerable deps
    - run: pytest tests/security/ -q                   # our security regression tests
```

"Three fast gates on every PR," she says. "`bandit --severity-level high` means the build breaks only on High findings, not on every Low-confidence nag — so a red build means something worth stopping for. `pip-audit --strict` fails on a vulnerable dependency. And our own security tests — the SQLi and XSS regression tests from last lesson — run like any other test." For Medium findings the team chose to gate too, she tightens the level, while still letting Low findings through as reports only:

```bash
bandit -r app/ --severity-level medium --confidence-level medium   # fail on Medium+ / Medium-confidence+
```

She runs it against a change that introduces `shell=True` and watches it fail:

```text
>> Issue: [B602] subprocess call with shell=True ... Severity: High
bandit: exit code 1
CI: security — FAILED
```

The author sees the failure on their pull request, fixes the one line, and pushes again:

```text
security ✔  SAST (0 new)   CI: security — PASSED
```

"Exactly right: the pipeline refused the change, told the author precisely what and where, and went green the moment it was fixed. The whole loop happened on the pull request, in minutes, before anything shipped." Then she handles the backlog problem honestly. The old app has pre-existing Low findings she does not want failing every build, so she baselines them:

```bash
# record today's known findings as an accepted baseline
bandit -r app/ -f json -o .bandit-baseline.json
# future runs fail only on findings NOT in the baseline
bandit -r app/ --baseline .bandit-baseline.json --severity-level high
```

"The baseline says 'this is the debt we already have; do not fail the build on it, but do not let it grow.' New High findings still break the build; the historical ones go into a backlog we burn down deliberately. Without this, turning on the gate would block every pull request on day one and the team would just disable it."

Finally she puts the slow check where it belongs — not on every PR, but nightly against a running build — and records suppressions as reviewed files:

```yaml
# nightly: DAST against a deployed instance (slower)
nightly-dast:
  schedule: "0 2 * * *"
  steps:
    - run: ./deploy-to-staging.sh
    - run: zap-baseline.py -t https://staging.internal/   # OWASP ZAP dynamic scan
```

She adds the secret scan — fast, and non-negotiable, because a committed credential is always a real finding:

```yaml
    - run: gitleaks detect --no-banner --redact   # secret scan: fail on any committed secret
```

The security tests the pipeline runs are ordinary tests that happen to assert security properties — the regression tests from last lesson, living in `tests/security/`:

```python
# tests/security/test_regressions.py (runs in CI on every PR)
def test_sqli_blocked(db):
    assert db.lookup("1 OR 1=1") == []          # parameterized query yields nothing
def test_weak_hash_absent(source):
    assert "md5" not in source.lower()          # no MD5 used for security
```

And the baseline she recorded is just data the tool reads — a list of the findings present today, which future runs treat as accepted:

```json
{ "results": [
  { "test_id": "B105", "filename": "app/legacy.py", "line_number": 42 }
] }
```

A green pipeline then carries a clear, trustworthy meaning:

```text
security ✔  SAST (0 new)  SCA (0 vulns)  secrets (none)  tests (14 passed)
CI: security — PASSED
```

"Fast checks gate every PR; the slow dynamic scan runs overnight. Everything that fails the build is real and new, suppressions are in the repo with reasons, and security now happens on every change without anyone remembering to run it. That is continuous security."

## Lab

You will build a gating security pipeline for the practice app.

1. **Add fast PR checks.** Wire SAST (`bandit`), the dependency audit (`pip-audit --strict`), and the security tests into CI so they run on every pull request.
2. **Gate on severity.** Configure the SAST step to fail the build on High (and optionally Medium) findings, and report Low ones without failing.
3. **Baseline the backlog.** Record the app's current findings as a baseline so the build fails only on *new* findings, not pre-existing debt. Note how you will burn the backlog down.
4. **Schedule DAST.** Add a slower dynamic scan (or a scripted dynamic probe suite) to run nightly or pre-release against a running build, not on every PR.
5. **Make suppressions explicit.** Put any suppressions in a reviewed file with reasons and dates. Prove a gate works by pushing a change that introduces a High finding and showing the build fail, then fixing it and showing it pass. Commit it all, and in your note explain the difference between gating on *new* findings versus *all* findings, and why it matters.

**Try it yourself:** add `bandit --severity-level high` as a step that runs on a file containing `shell=True`, and confirm the step exits non-zero (a failed build). Then fix the code and confirm it passes. Seeing the gate both fail and pass is how you know it actually protects the branch.

## Common mistakes

- **Manual scans only.** A scan run "when we remember" misses the busy-day merge that breaks you. Automate it into CI.
- **Gating on everything at once.** Turning on a gate that fails on all historical findings blocks all work and gets disabled. Baseline, then burn down.
- **Gating on Low-severity noise.** If every Low finding breaks the build, the team learns to ignore red. Fail on High/Medium; report the rest.
- **Silent suppressions.** Tuning the gate outside code review hides real bugs. Suppressions belong in a reviewed file with reasons.
- **Only fast checks.** SAST/SCA on every PR is great, but without a scheduled DAST you never test the running app. Put the slow scan on a schedule.
- **No proof the gate works.** A gate never seen to fail is a gate nobody trusts. Demonstrate a deliberate failure.

## Go deeper

The deepest reason to shift security left is economic: the cost of a defect rises sharply the later it is caught. A pattern flagged by SAST on a pull request is a two-minute fix by the person who wrote it; the same flaw found by a penetration test months later is a ticket, a context-switch, and a re-test; found in production it is an incident with customer impact. Putting the checks on the pull request is not just tidy — it is the cheapest place on the entire timeline to fix a security bug, which is why continuous, gating CI pays for itself many times over.

Baselining and diff-based gating are what make security CI survivable on a real, pre-existing codebase. The naive approach — fail on every finding — works only on a greenfield project; on everything else it is dead on arrival. The professional approach accepts today's debt explicitly, prevents it from growing, and pays it down on a schedule. This is the same philosophy as a test-coverage ratchet: you are not required to be perfect today, only to not get worse, and to improve deliberately.

Running the exact pipeline checks locally, before pushing, is the habit that makes the gate feel like help rather than an obstacle. A one-line script or `make` target that runs the same fast checks the server will run means a red build almost never surprises anyone:

```bash
# pre-push: run what CI will run, fail early
bandit -r app/ --baseline .bandit-baseline.json --severity-level high \
  && pip-audit -r requirements.txt --strict \
  && pytest tests/security/ -q \
  && echo "security checks passed locally"
```

When contributors can reproduce the gate in one command, they fix issues before review instead of discovering them in a failed pipeline — and the gate stops being something done *to* them and becomes something they run *themselves*.

A healthy security pipeline is ultimately a *trust* artifact. Its job is to let the team believe that a green build means "no new security problems" strongly enough that a red build actually stops them. Everything in this lesson — gating on severity, gating on new findings, explicit reviewed suppressions — exists to protect that trust. The moment the team learns to merge past a red security check, the pipeline has failed regardless of how many tools it runs.

There is a cultural dimension to this that matters as much as the YAML. A gating security pipeline changes *who* owns security and *when* they think about it. Before it, security is an event — a review, an audit, a scramble — owned by a specialist who arrives late and says no. After it, security is a property of the everyday pull-request loop, surfaced to the author while the change is fresh, in the same place as the failing unit test and the lint error. That shift — from security-as-gatekeeper to security-as-feedback — is the real prize, because it scales: the specialist's scarce attention goes to tuning the gates and hunting the flaws automation cannot, while the routine checks run for everyone, all the time, without anyone's heroics. A well-built pipeline does not just catch bugs; it quietly teaches the whole team what a security bug looks like, one red build at a time, which over months raises the security of everything they write.

## Check yourself

1. What does "shift left" mean and why does it matter? **Answer:** Move security checks as early as possible (to the commit/PR), because a bug caught there is far cheaper to fix than one caught in production.
2. Why gate on *new* findings rather than all findings? **Answer:** A new gate on an old app surfaces pre-existing debt; failing on all of it blocks every build. A baseline fails only on newly-introduced findings so the code cannot get worse while the backlog is paid down.
3. Why run DAST nightly instead of on every pull request? **Answer:** DAST needs a deployed, running instance and is slower; running it on a schedule keeps PRs fast while still testing the running app regularly.
4. Why must suppressions be explicit and reviewed? **Answer:** A silent suppression is indistinguishable from a missed bug; putting it in a reviewed file with a reason and date keeps the gate honest.
5. Why gate on High/Medium severity but only report Low? **Answer:** So a broken build reliably means something worth stopping for; failing on Low noise trains the team to ignore red and destroys the gate's value.

## Your variation

Describe the pipeline you built as a table: for each check (SAST, SCA, secret scan, security tests, DAST), say when it runs (PR / merge / nightly) and what severity fails the build. Add one sentence on how you would burn down the baseline backlog over time. Commit it with the pipeline.

## Workplace note

Continuous, gating security testing is what separates teams that *do* application security from teams that merely *know about* it. The tools from last lesson only protect you if they run on every change and stop the ones that matter — and they only keep protecting you if the gate stays trusted, which means gating on real, new findings and keeping suppressions honest. An engineer who can wire SAST, SCA, secret scanning, and security tests into a pipeline, baseline an existing codebase sensibly, schedule the slow scans, and prove the gate both fails and passes is building the machinery that makes security a property of the system rather than a heroic act. This is exactly how the pipeline you are learning in — the one checking this very repository — is built, and learning to build one yourself is among the most directly employable skills in this entire course.
