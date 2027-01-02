---
id: m1-sca
lang: en
title: "Vulnerable dependencies and software composition analysis"
minutes: 150
outcomes:
  - "Find vulnerable dependencies."
  - "Understand transitive risk."
  - "Update and remediate safely."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Secure the code you didn't write

Open any modern application and most of the code running in production is not ours — it is third-party libraries, and their dependencies, and *their* dependencies. That is normal and good; nobody should re-implement a web framework. But it means that a vulnerability in a library we never chose to think about becomes *our* vulnerability, in *our* app, exposing *our* users. The infamous breaches of the last decade were often exactly this: a known flaw in a common component, left unpatched.

Your job this week begins with **software composition analysis** (SCA): finding the known-vulnerable dependencies in an app — both the ones we listed directly and the ones pulled in behind them — judging the risk, and remediating safely by updating. By the end you will audit a practice app, triage what you find, fix it, and prove it clean.

## Before you begin

You need Python 3 and two tools: `pip-audit` (the SCA scanner) and `cyclonedx-py` (for next lesson's SBOM). Install them into your practice environment:

```bash
python3 -m pip install --user pip-audit cyclonedx-bom
pip-audit --version && cyclonedx-py --version
```

`pip-audit` checks your dependencies against public vulnerability databases (the Python advisory DB and OSV). You do not need to memorise any CVE; the tool does the lookup. You should be comfortable editing a `requirements.txt` and running a command. Keep a scratch folder with a `requirements.txt` you can edit freely — you will deliberately put a vulnerable version in it and then fix it.

This lesson also lines up with this platform's own repository rule to **pin versions for every package**: pinning is what makes an audit meaningful and a fix reproducible.

## Concept

A dependency is code you run but did not write. SCA is the practice of knowing exactly which dependencies you run and whether any of them have *known* vulnerabilities — ones with a public advisory and, usually, a fixed version.

The scale is the thing to grasp first. In a typical application, the code the team wrote is a thin shell around a large body of third-party code: a handful of direct dependencies routinely resolve to dozens or hundreds of packages once every transitive dependency is counted. That means the *majority* of the code executing in production — and therefore the majority of the places a vulnerability can live — was written by people you will never meet, on a schedule you do not control. You are responsible for all of it the moment you ship it. SCA exists because no human can read hundreds of libraries looking for known flaws, but a tool can check every one against the world's advisory databases in seconds.

**Direct vs transitive.** A **direct** dependency is one you listed yourself (`flask` in your requirements). A **transitive** dependency is one pulled in by a direct one (Flask pulls in Werkzeug, Jinja2, click, and more). You did not choose the transitive ones, but you run them, and a vulnerability in one is still your problem. Most of the packages in a real app are transitive, which is why "I only use a few libraries" is never the whole story.

**Known vulnerabilities.** SCA finds *known* issues — those published as advisories (CVE / PYSEC / GHSA IDs) in databases the scanner checks. It does not find novel bugs; it finds the ones the world already knows about and, crucially, tells you which version fixes each. That is its power: turning "is any of my giant dependency tree dangerous?" into a short, actionable list.

**How a scanner works.** It reads your dependency manifest or lockfile, resolves the full tree (direct + transitive) with exact versions, and checks each package-version against the advisory databases. Pinned versions make this exact and reproducible; unpinned ranges make it fuzzy.

**Remediation.** The usual fix is to **update** to a version at or above the advisory's fix version. When there is no fix yet, you assess: is the vulnerable code path reachable in how *we* use the package? Can we remove the dependency, replace it, or apply a mitigation? You do not always have to panic — but you must decide deliberately, not ignore it.

| Finding                         | First move                          | If no fix exists yet                  |
|---------------------------------|-------------------------------------|---------------------------------------|
| Direct dep, fix version exists  | Update to the fixed version         | —                                     |
| Transitive dep, fix exists      | Update the parent, or pin the fixed child | Pin a safe version / override     |
| No patched version              | Assess reachability + exposure      | Mitigate, replace, or remove the dep  |
| Dependency unmaintained         | Plan a replacement                  | Fork + patch as a last resort         |
| Dev-only dependency             | Fix, but lower urgency than runtime | Isolate from production builds        |

Severity guides urgency, but *exploitability in your context* guides the real decision:

| Signal                          | Raises urgency                      | Lowers urgency                        |
|---------------------------------|-------------------------------------|---------------------------------------|
| Severity (CVSS)                 | Critical/High                       | Low/None                              |
| Reachability                    | The vulnerable function is called   | Code path never used by us            |
| Exposure                        | Reachable from untrusted input      | Internal/offline only                 |
| Fix availability                | A patched version exists            | No patch (needs mitigation)           |

## Watch it done

Hawa audits a service whose `requirements.txt` pins an old library. She runs the scanner against the requirements file:

```bash
pip-audit -r requirements.txt --progress-spinner off
```

```text
Name   Version ID            Fix Versions
------ ------- ------------- ------------
jinja2 2.11.2  PYSEC-2021-66 2.11.3
```

"One package, a known advisory, and the tool even tells me the version that fixes it — 2.11.3," she says. "I do not need to know the CVE by heart; I need to act on it." She checks whether the app relies on anything that would break on an upgrade, then bumps the pin — here, well past the fix, to a current release:

```text
# requirements.txt  (before -> after)
- jinja2==2.11.2
+ jinja2==3.1.6
```

She re-runs the scanner to prove the fix:

```bash
pip-audit -r requirements.txt --progress-spinner off
```

```text
No known vulnerabilities found
```

"That is the loop: scan, see the finding and its fix version, update, re-scan until clean. Proving it clean matters as much as the fix."

Then she makes the transitive point. The app lists Flask, but Flask drags in a tree of packages she never typed:

```text
Flask==2.0.0
 └─ Werkzeug>=2.0, Jinja2>=3.0, click>=7.1.2, itsdangerous>=2.0, MarkupSafe
```

"I listed Flask. I got Werkzeug, Jinja2, click, itsdangerous and MarkupSafe as well — transitive dependencies. A vulnerability in any of them is mine to deal with, even though I never chose them. The scanner resolves this whole tree, which is why it catches things I would never find by reading my own requirements." She makes the tree concrete with `pipdeptree`, which draws what one direct dependency actually drags in:

```bash
pipdeptree -p flask
```

```text
Flask==3.0.0
├── blinker [required: >=1.6.2, installed: 1.9.0]
├── click [required: >=8.1.3, installed: 8.5.0]
├── itsdangerous [required: >=2.1.2, installed: 2.2.0]
├── Jinja2 [required: >=3.1.2, installed: 3.1.6]
│   └── MarkupSafe [required: >=2.0, installed: 3.0.3]
└── Werkzeug [required: >=3.0.0, installed: 3.1.9]
    └── MarkupSafe [required: >=2.1.1, installed: 3.0.3]
```

"One line in my requirements, seven packages running. MarkupSafe even appears twice, pulled in by two different parents. This is why auditing only what I typed is auditing a fraction of what I run."

Finally she shows a finding with **no fixed version yet** to make the judgement concrete:

```text
Name     Version ID             Fix Versions
-------- ------- -------------- ------------
somelib  1.4.0   PYSEC-20XX-NN  (none)
```

"No patch. Now I assess: do we actually call the affected function? Is it reachable from user input? If yes, I mitigate — pin away from it if a safe version exists, replace the library, or remove it. If the vulnerable path is genuinely unreachable in how we use it, I record that decision with a reason and a date to re-check. What I do *not* do is silently ignore it." To stop regressions, she wires the scan into CI so a vulnerable dependency fails the build:

```bash
# CI step: fail the build on a known-vulnerable dependency
pip-audit -r requirements.txt --strict --progress-spinner off
```

"Scan, triage by fix-and-reachability, remediate, re-scan, and automate so it stays fixed."

## Lab

You will audit and remediate the practice app's dependencies.

1. **Inventory.** Confirm the app's dependencies are pinned. Run `pip-audit -r requirements.txt` (or the app's manifest) to get the full list of findings, direct and transitive.
2. **Triage.** For each finding, record: package, version, advisory ID, whether a fix version exists, and a first-pass urgency using the severity + reachability signals from the tables.
3. **Remediate.** Update each vulnerable dependency to its fix version (or the parent, for a transitive one). For any finding with no fix, write a short, dated decision: mitigate, replace, remove, or accept-with-reason.
4. **Prove it.** Re-run the scanner until it reports no known vulnerabilities (or only the documented, deliberately-accepted ones).
5. **Automate.** Add the scan to the app's CI so a future vulnerable dependency fails the build, and commit. In your note, explain the difference between a direct and a transitive dependency using one real example from the app.

**Try it yourself:** in your scratch folder, pin `jinja2==2.11.2`, run `pip-audit`, read the fix version it gives you, bump the pin, and re-run until clean — exactly as in *Watch it done*. Do this once before touching the app and the real audit will feel routine.

## Common mistakes

- **Auditing only direct dependencies.** Most of your code is transitive. Audit the resolved tree, not just the packages you typed.
- **Unpinned versions.** A range like `jinja2>=2` makes audits and fixes non-reproducible — you cannot tell what actually shipped. Pin exact versions.
- **Chasing severity alone.** A "critical" in a code path you never call may be lower priority than a "medium" reachable from user input. Use reachability and exposure, not just CVSS.
- **Fixing once and moving on.** New advisories land every week. Without a scan in CI, today's clean app is vulnerable next month.
- **Blind upgrades.** Bumping a major version can break your app. Update deliberately, run your tests, and pin the result.
- **Ignoring a no-fix finding.** "No patch" is not "no problem" — it is a decision to make and record, not to skip.

## Go deeper

**Lockfiles** (`requirements.txt` with hashes, `poetry.lock`, `package-lock.json`) record the *exact* resolved tree, which is what makes an audit trustworthy and a build reproducible. Audit the lockfile, not a loose manifest, wherever you can — it is the ground truth of what runs.

**Reachability analysis** is the frontier of SCA. A simple scanner flags any vulnerable package present; a reachability-aware scanner tries to tell whether your code actually calls the vulnerable function. The second is far more useful for triage, because most flagged vulnerabilities in a big tree are not reachable from your code — but proving that by hand is work, which is why the signal tables above matter.

**Automated update tools** like Dependabot and Renovate open pull requests that bump a vulnerable dependency to its fix version, run your tests, and let you merge. Combined with a CI audit that fails on known vulnerabilities, they turn dependency security from a periodic scramble into a steady, low-effort stream — which is the only way it survives contact with a real release schedule.

An advisory ID (CVE, PYSEC, GHSA) is just a handle into a database entry that describes the flaw, its severity, the affected versions, and the fix. You look them up when triaging; you do not memorise them. The scanner's job is to connect *your* versions to *those* entries.

**A triage record** turns a raw scan into a decision log. Even a plain table you keep with the app makes the work auditable and stops the same finding being re-litigated every week:

```text
package   version  advisory        fix      reachable?  decision            review
jinja2    2.11.2   PYSEC-2021-66   2.11.3   yes         update -> 3.1.6     done
somelib   1.4.0    PYSEC-20XX-NN   (none)   no          accept, re-check    2027-04-01
```

**Other ecosystems, same idea.** Every package manager has an SCA front-end. The workflow is identical — resolve the tree, check against advisories, update to the fix:

```bash
npm audit            # Node.js: audits package-lock.json, shows fixes
npm audit fix        # applies safe updates automatically
# cargo audit (Rust), bundler-audit (Ruby), govulncheck (Go) all mirror this
```

The tool changes with the language; the discipline — scan the full tree, triage by fix-and-reachability, update, re-scan, automate — does not.

It is worth understanding the **lifecycle of a known vulnerability**, because it explains why SCA is a continuous practice rather than a one-time gate. A flaw is discovered (by a researcher, a maintainer, or an attacker); it is reported and, ideally, fixed in a new release; an advisory is published with an ID, the affected version range, and the fix version; the advisory lands in the databases your scanner checks; and from that moment, every app still running an affected version is flagged. The crucial consequence: a dependency that is *clean today* can be *flagged tomorrow* without you changing a single line — because the world just learned something new about a version you already ship. That is why "we audited at launch" is never enough, and why the only durable answer is an audit that runs on every change and on a schedule. The vulnerability did not appear in your code; the *knowledge* of it appeared in the database, and your scanner is how you stay in sync with that knowledge.

A last nuance that separates confident practitioners from the rest: **"just upgrade everything to latest" is not a strategy.** Blind, wholesale upgrades break applications — a major version bump can change an API your code relies on, and a surprise transitive change can shift behaviour in ways your tests may not cover. The professional move is targeted: upgrade the specific packages the audit flags, to the specific versions that fix them, run your test suite, and pin the result. Where a fix requires a major-version jump that would break you, that is a small project of its own — scheduled, tested, reviewed — not a reckless `pip install -U`. SCA tells you *what* must change and *why*; your judgement and your tests govern *how* you change it safely.

## Check yourself

1. What is the difference between a direct and a transitive dependency? **Answer:** A direct dependency is one you list yourself; a transitive one is pulled in by a direct dependency. You run and are responsible for both.
2. Does SCA find brand-new, unknown bugs? **Answer:** No — it finds *known*, published vulnerabilities (with advisory IDs) in the versions you use, and usually the version that fixes each.
3. Why pin exact versions before auditing? **Answer:** Pinning makes the resolved tree exact, so the audit and any fix are reproducible; ranges make it ambiguous what actually ran.
4. A critical finding sits in a function your app never calls. Top priority? **Answer:** Not necessarily — reachability and exposure matter. An unreachable critical may rank below a reachable medium; decide and record the reasoning.
5. Why add the scan to CI? **Answer:** New advisories appear constantly; a CI audit fails the build on a newly-known vulnerable dependency so a clean app stays clean.

## Your variation

Take one transitive dependency from the practice app, trace which direct dependency pulled it in, and write a sentence explaining why you are still responsible for its security even though you never listed it. Commit it with your remediation.

## Workplace note

Software composition analysis is one of the highest-return security practices a team can adopt, because most of an application's code — and therefore much of its risk — is dependencies. It is also one of the most *teachable* and measurable: unlike subtle logic bugs, a known-vulnerable dependency is a concrete, named, fixable thing, and the loop of scan-triage-fix-rescan is the same on every project in every language. An engineer who can audit the full resolved tree, read a finding and its fix version, triage by reachability rather than panic by severity, remediate safely, and wire the scan into CI is directly closing the gap that caused some of the most damaging breaches on record. This is everyday, measurable security work, and it is expected of anyone shipping modern software.
