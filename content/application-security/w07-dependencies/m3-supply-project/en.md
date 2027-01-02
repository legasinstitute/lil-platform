---
id: m3-supply-project
lang: en
title: "Project: secure a practice app's dependencies and supply chain"
minutes: 150
outcomes:
  - "Secure an app's whole dependency posture."
  - "Automate dependency security."
  - "Document and maintain it."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Make dependencies a managed, safe part of the app

This is the week's project, and it turns two lessons into one standing capability. Right now the practice app's dependencies are an invisible risk: nobody knows exactly what is in there, whether any of it is vulnerable, or whether what installs is what was intended. Your job is to change that — to make the app's dependency and supply-chain posture **known, clean, verified, automated, and documented**, so that dependencies become a managed part of the app rather than a blind spot.

You will combine W7.1 (find and fix known-vulnerable dependencies) and W7.2 (SBOM and supply-chain defences) into a single posture with automation that keeps it true, and produce portfolio piece #19: a real, continuously-defended dependency posture. Treat this as the artifact you would hand an employer or a customer who asks, "how do you manage the third-party risk in your software?" — not a paragraph of reassurance, but a working system they can inspect: an inventory, a clean audit enforced by a gate, verifiable installs, and a written routine with an owner's name on it.

## Before you begin

You need the tools from this week — `pip-audit` and `cyclonedx-py` — and access to the practice app's repo on a branch:

```bash
pip-audit --version && cyclonedx-py --version
```

You should have completed W7.1 and W7.2, because this project assumes you can audit, remediate, generate an SBOM, and pin with hashes. Work on a branch; you will commit the SBOM, the hardened requirements, the CI automation, and a posture document together.

Budget your time so that the automation and documentation get built, not just the one-time cleanup. It is tempting to spend the whole session driving the audit to zero and then stop — but an app audited clean with no CI gate and no SBOM is exactly the "clean today, unknown tomorrow" trap this project exists to escape. If you are short on time, a smaller dependency set that is fully automated and documented beats a larger one that was merely cleaned once by hand.

## Concept

A secure dependency posture is five things held together, not a one-time cleanup:

**Known.** You have a complete, current inventory — an SBOM — of every component, direct and transitive. You can answer "what is in this app?" exactly.

**Clean.** An SCA audit shows no known-vulnerable dependencies, or only ones with a written, dated, deliberate exception.

**Verified.** Dependencies are pinned to exact versions *and* integrity hashes, so installs are reproducible and tampered artifacts are rejected; sources and names are checked against trusted registries.

**Automated.** CI runs the audit on every change and fails the build on a newly-known vulnerable dependency, and (ideally) an update bot opens fix pull requests. This is what keeps the posture true after today, which is the whole point — dependency security decays faster than almost anything else.

**Documented and maintained.** A short posture document records what is in place and the cadence for keeping it so (regenerate the SBOM on change, review findings weekly, apply updates promptly), so the next engineer can keep it alive.

The difference between a one-time audit and a posture is automation and documentation. An app audited once is clean today and unknown tomorrow; an app with CI auditing, hash-verified installs, a maintained SBOM, and a written cadence stays defended.

It helps to picture the two futures concretely. Imagine a serious advisory drops at 9am on a Tuesday for a library deep in your dependency tree. The team *without* a posture spends the morning in a panic: someone tries to remember which services use the library, others grep through repositories and build logs, nobody is sure whether the vulnerable version is the one that actually shipped, and the answer to "are we exposed?" arrives — partial and nervous — sometime that afternoon. The team *with* a posture opens the SBOM, confirms in one query whether the component and version are present, checks the reachability note already on file, and has a definitive answer in minutes; if a fix is needed, the update bot has likely already opened the pull request. Same advisory, same codebase, completely different Tuesday. The posture is not bureaucracy — it is the difference between answering a security question with a lookup and answering it with a fire drill.

A posture is also a *capability the whole organisation leans on*, not a property of one engineer's diligence. Because it is written down, automated, and owned, it survives that engineer leaving, a reorganisation, or a quiet quarter when nobody is thinking about dependencies. That durability is exactly what customers, auditors, and incident responders are really asking about when they request your SBOM or your dependency policy: not "did you audit once" but "can you keep answering, reliably, without heroics."

| Posture element | Artifact / control               | Keeps it true                         |
|-----------------|----------------------------------|---------------------------------------|
| Known           | `sbom.json` (CycloneDX)          | Regenerate on every dependency change |
| Clean           | `pip-audit` clean (or exceptions)| CI audit fails the build on new vulns |
| Verified        | Pinned versions + `--hash`       | `--require-hashes` on install         |
| Automated       | CI step + update bot             | Runs on every PR; bot opens fix PRs   |
| Documented      | Posture note + cadence           | Weekly review; owner assigned         |

| Maintenance cadence | Action                                   |
|---------------------|------------------------------------------|
| Every change / PR   | CI audit + regenerate SBOM               |
| Weekly              | Review findings; merge update-bot PRs    |
| On advisory         | Assess exposure; patch promptly          |
| Quarterly           | Prune unused dependencies                |

## Watch it done

Hawa takes the practice app from "unknown" to "managed" in the five moves. First, **known**: she regenerates the SBOM from the pinned requirements so there is a current inventory to reason about.

```bash
cyclonedx-py requirements requirements.txt > sbom.json
```

Then **clean**: she audits, and drives the findings to zero by updating to fix versions (W7.1), re-running until the scanner is satisfied.

```bash
pip-audit -r requirements.txt --progress-spinner off
```

```text
No known vulnerabilities found
```

Then **verified**: she pins with integrity hashes and confirms a hash-checked install, so what lands is provably what she intends.

```text
jinja2==3.1.6 --hash=sha256:0137fb05990d35f1275a587e...
markupsafe==3.0.2 --hash=sha256:...
```

```bash
pip install --require-hashes -r requirements.txt
```

Then **automated** — the move that makes it a posture rather than a chore. She adds a CI job that audits on every change and fails the build on a known-vulnerable dependency, and regenerates the SBOM so it never goes stale:

```yaml
# .github/workflows snippet (illustrative): audit + SBOM on every PR
- name: Dependency audit
  run: pip-audit -r requirements.txt --strict --progress-spinner off
- name: Refresh SBOM
  run: cyclonedx-py requirements requirements.txt > sbom.json
```

"With this, a contributor who adds a vulnerable dependency gets a red build, not a silent risk," she says. "And the SBOM is regenerated automatically, so it always reflects what actually ships." She notes that an update bot (Dependabot/Renovate) can open the fix PRs, turning remediation into review-and-merge.

She also proves the gate actually bites, because a gate nobody has seen fail is a gate nobody should trust. She drops an old pin into a scratch copy and runs the audit command CI uses:

```bash
pip-audit -r scratch-old.txt --strict --progress-spinner off; echo "exit=$?"
```

```text
Found known vulnerabilities ...
exit=1
```

"Non-zero exit — in CI that is a failed build. The gate works." And she shows how the SBOM answers the question that matters when the next advisory drops:

```python
import json
bom = json.load(open("sbom.json"))
affected = [c["name"]+"@"+c["version"] for c in bom["components"]
            if c["name"].lower() == "jinja2"]           # the just-announced package
print("are we affected?", affected or "no")
```

```text
are we affected? ['jinja2@3.1.6']
```

"Seconds, not days. The inventory turns a frightening advisory into a one-line lookup."

Finally **documented and maintained**: she writes the posture so the next person can keep it alive.

```text
Dependency & supply-chain posture (practice app)
- Known:      sbom.json (CycloneDX 1.6), regenerated in CI on every change
- Clean:      pip-audit clean; 0 accepted exceptions
- Verified:   all deps pinned + --hash; installs use --require-hashes
- Sources:    names checked vs official index; internal-first resolution
- Automated:  CI audit fails build on known vulns; update bot opens fix PRs
- Cadence:    CI every PR; findings reviewed weekly; unused deps pruned quarterly
- Owner:      platform team
```

"Known, clean, verified, automated, documented. The dependencies are no longer a blind spot — they are a managed, continuously-defended part of the app."

## Lab

You will build the full posture for the practice app and commit it. Work the five moves in order.

1. **Known.** Generate a current CycloneDX SBOM (`sbom.json`) listing every component, and commit it.
2. **Clean.** Run `pip-audit`, remediate every finding (update to fix versions; for any no-fix finding, a dated written exception), and re-run until clean.
3. **Verified.** Pin every dependency to an exact version and an integrity hash; confirm `pip install --require-hashes` succeeds. Note how names/sources are checked.
4. **Automated.** Add a CI step that audits on every change and fails on known-vulnerable dependencies, and regenerate the SBOM in CI. (If the app uses an update bot, enable it.)
5. **Documented.** Write the posture document (as in *Watch it done*) with the maintenance cadence and an owner. Commit the SBOM, hardened requirements, CI automation, and posture together.

**Try it yourself:** after step 4, add a deliberately old pin to a scratch copy of the requirements and confirm the CI audit command fails (`pip-audit --strict` returns non-zero). Watching the gate actually reject a vulnerable dependency is how you know the automation works — a gate you never saw fail is a gate you do not trust.

## Common mistakes

- **Auditing once, never again.** Without CI automation the app is clean today and unknown next week. The posture *is* the automation.
- **A stale SBOM.** An inventory that is not regenerated on change lies about what ships. Regenerate it in CI.
- **Pinning without hashes.** Reproducible version, unverified bytes. Use `--hash` + `--require-hashes`.
- **No owner or cadence.** "Someone will keep it updated" means no one will. Assign an owner and a review rhythm.
- **Silent exceptions.** A no-fix finding left undocumented looks identical to one that was missed. Write dated, reasoned exceptions.
- **A CI gate nobody tested.** If you never saw the audit fail a build, you do not know it works. Prove it with a deliberate vulnerable pin.

## Go deeper

The strongest postures add **provenance verification** (Sigstore/SLSA) on top of this foundation, so that even a correctly-named, hash-pinned package is checked for where and how it was built. That is the direction the industry is moving, and the posture you build here is exactly the base it extends: inventory, integrity, automation, and documentation first; provenance next.

An SBOM that is consumed by a **continuous monitor** becomes an early-warning system: stored with each build and checked against new advisories, it alerts you the moment a component you ship is implicated — before an attacker can rely on you not knowing. Wiring the SBOM to monitoring is what separates a compliance artifact from a live defence.

Finally, the human cadence matters as much as the tooling. The teams that stay secure are not the ones that audit hardest once, but the ones that review findings on a rhythm, merge update-bot PRs promptly, and prune what they no longer use. Tools make the posture possible; the cadence keeps it alive, which is why the project asks you to write the cadence down and name an owner.

**Exceptions, in writing.** Sometimes a finding has no fix and you judge it unreachable or low-exposure. That decision is legitimate — but only if it is recorded, dated, and scheduled for re-check, so it is distinguishable from a finding that was simply missed. Keep an exceptions file the audit can honour:

```text
# audit-exceptions.txt — reviewed, dated, owned
PYSEC-20XX-NN  somelib==1.4.0  reason: vulnerable parser not used by us  re-check: 2027-04-01  owner: platform
```

An exception with a reason and a re-check date is accountability; an undocumented ignore is a hole. The difference is one line of text and a calendar entry.

**Run it the way CI does, locally.** The fastest feedback loop is to run the exact gate before you push, so a red build never surprises you:

```bash
# one command developers run before pushing
pip-audit -r requirements.txt --strict --progress-spinner off \
  && cyclonedx-py requirements requirements.txt > sbom.json \
  && echo "deps clean; SBOM refreshed"
```

Wrapping that in a `make audit` target or a pre-push hook means the posture is checked continuously by habit, not only by the server — and contributors learn the gate before it ever blocks them.

One more discipline makes the posture measurable and therefore improvable: **track a few simple numbers over time.** How long does a known-vulnerable dependency survive between the advisory appearing and the fix shipping (your "time to remediate")? How many open findings are there right now, and how many are documented exceptions versus unaddressed? When did the SBOM last regenerate? None of these needs a fancy dashboard — a line in the posture document updated at each weekly review is enough. But numbers turn "we take dependencies seriously" into something you can actually show is true and see getting better or worse. A posture you cannot measure is a posture you cannot defend in a review, and one nobody can tell is slipping until it has already slipped.

The posture also belongs *in the development lifecycle*, not beside it. The audit runs in CI alongside the tests; the SBOM is an artifact of the build like any binary; the update-bot PRs flow through the same review as feature work; the exceptions file lives in the repo next to the code it concerns. Folding dependency security into the everyday pull-request loop is what makes it sustainable — it becomes part of how the team ships, not a separate chore that competes with shipping and therefore loses. That integration, more than any single tool, is what carries a posture from "set up once in a burst of enthusiasm" to "still true a year from now."

## Check yourself

1. What makes a dependency posture different from a one-time audit? **Answer:** Automation and documentation — CI auditing, hash-verified installs, a maintained SBOM, and a written cadence keep it true over time, where a one-time audit is clean only today.
2. Why regenerate the SBOM in CI? **Answer:** Dependencies change; an SBOM that is not regenerated on every change becomes stale and misrepresents what actually ships.
3. Why does the CI audit use `--strict` (non-zero exit on findings)? **Answer:** So a known-vulnerable dependency fails the build, blocking the risk instead of merely reporting it.
4. How should a no-fix finding appear in the posture? **Answer:** As a dated, reasoned, written exception — never silently omitted, so it is distinguishable from a missed finding.
5. Why assign an owner and cadence? **Answer:** Dependency security decays; a named owner and a review rhythm ensure the posture is actually maintained rather than quietly rotting.

## Your variation

Add a "what happens when a new advisory drops" paragraph to your posture: describe, step by step, how your automation and SBOM let the team answer "are we affected?" and remediate quickly. Commit it with the project.

## Workplace note

A managed dependency and supply-chain posture — known, clean, verified, automated, documented — is exactly what a security review, a customer questionnaire, or an auditor will probe, and it is what separates teams that weather the next big advisory from teams that scramble. It is also a capability that compounds: once the SBOM generation, the CI audit, the hash-verified installs, and the cadence are in place, every new service the team builds inherits them as a template, and the marginal cost of keeping the next app secure drops close to zero. That is the real prize — not a single clean audit, but a repeatable machine for staying clean that the whole organisation can stand behind and that keeps working long after the enthusiasm of setting it up has faded. An engineer who can take an app from "we are not sure what is in it" to a committed SBOM, a clean audit enforced in CI, hash-verified installs, and a written maintenance cadence has built something a whole organisation relies on. This project is the one that proves you can make third-party code a safe, managed part of what you ship, rather than an invisible risk you are quietly hoping nobody exploits before you notice.
