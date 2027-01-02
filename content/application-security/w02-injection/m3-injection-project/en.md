---
id: m3-injection-project
lang: en
title: "Project: eliminate injection in a practice app"
minutes: 150
outcomes:
  - "Find every injection point in an app systematically."
  - "Fix each with the correct permanent defence (parameterisation, safe APIs)."
  - "Add allow-list validation as defence in depth, then verify and document the remediation."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Make an app injection-proof

Systematically eliminate injection from your practice app. Find every injection point, fix each with the correct permanent defence, add validation as defence in depth, then verify and document the remediation. The deliverable is an app that is injection-proof *by construction* — and a before/after that proves it. This is your Week 2 proof.

## Before you begin

Work in your practice app with its database and any shell/template usage. You will test each fix the way the earlier missions did — the attack that worked before must fail after.

```console
$ grep -rnE "execute\(.*\+|os\.system|shell=True|render_template_string" app.py
app.py:41: q = "SELECT * FROM users WHERE name = '" + name + "'"
app.py:77: os.system("ping -c1 " + host)
```

The one idea to hold: **eliminating injection is a systematic sweep, not a spot-fix — you find every place input meets an interpreter, apply the structural fix, and prove each one closed.** Missions 1 and 2 gave you the two structural fixes (parameterise SQL; argument-array/safe-API for commands and templates) and the one principle behind them. This project is the discipline of doing it *completely*: one missed concatenated query or one `shell=True` reopens the class, so you grep for the patterns, fix each, add allow-list validation as the second layer, and document a before/after per point. An app is injection-proof only when *every* input-to-interpreter path is structurally safe.

## Concept

The sweep has four parts.

### 1. Find every injection point

Search for the dangerous patterns across the codebase, not just the pages you remember:

```bash
# SQL built by concatenation / f-strings
grep -rnE "execute\(.*(\+|%|\.format|f\")" .
# shells
grep -rnE "os\.system|subprocess.*shell=True|popen" .
# templates rendered from input
grep -rnE "render_template_string|Template\(.*request|eval\(|exec\(" .
```

Add the non-code paths too: stored values that are later used in a query, and file names/paths built from input.

### 2. Fix each with the structural defence

| Point found | Fix |
|---|---|
| concatenated SQL | parameterised query (`execute(sql, params)`) |
| `os.system`/`shell=True` | `subprocess.run([...])`, no shell |
| user template rendered as code | pass input as data into a fixed template |
| path built from input | validate against an allow-list; never pass raw input to the filesystem |

### 3. Add allow-list validation (second layer)

For each input, define what valid looks like and reject the rest — knowing this narrows input but is not the fix.

### 4. Verify and document

For each point, record a before/after: the payload that worked before, and proof it fails now.

```text
INJ-01  SQL in login (app.py:41)
  before: name="' OR '1'='1"  -> returned all users (auth bypass)
  fix:    parameterised query (app.py:41)
  after:  same input -> 0 rows; normal login unchanged
```

## Watch it done

Hawa sweeps the practice app. `grep` finds three points: the login query (concatenated SQL), the network-tools ping (`os.system`), and a "preview" feature that renders a user-supplied template. She fixes each structurally — parameterise, argument-array, render-as-data — adds an allow-list on each input, and for every one records the before payload and the after proof. She connects the app's database as a least-privileged account as a final backstop. "Injection-proof by construction means *every* path, not most," she says. "The grep is how I know I did not leave one behind, and the before/after is how the team knows each fix actually holds."

## Lab: Week 2 proof

1. **Find** every injection point in your practice app (SQL, command, template, path) with a documented search.
2. **Fix** each with the correct structural defence (parameterisation, argument arrays, safe rendering).
3. **Add** allow-list validation per input as defence in depth.
4. **Verify** each fix with a before/after (the old payload now fails; normal use works).
5. **Commit `injection-remediation.md`** plus the fixed code — the search, the fixes, and the before/after table. This is portfolio piece #4.

**Try it yourself:** after you think you are done, run your search patterns one more time and also add one you did not use before (e.g. string-built `ORDER BY`, or a query assembled in a helper function two files away). The second sweep, with a pattern you did not start with, is what catches the injection point the first sweep's assumptions missed — completeness is the whole point of this project.

## Common mistakes

- Fixing the pages you remember, not the code you have. A systematic `grep`-driven sweep is the only way to be sure; memory misses helpers and rarely-used endpoints.
- Leaving one `shell=True` or one concatenated query. The class is only closed when *every* path is structural; one survivor reopens it.
- Documenting the fix but not proving it. A before/after with the actual payload is what shows the fix holds and lets a reviewer trust it.
- Forgetting least privilege. Even a fully parameterised app should use a restricted DB account so a future raw-SQL slip has a small blast radius; note it as the backstop.
- Calling validation the fix. Validation is the second layer; the structural defence is the fix, and the report should say so for each point.

## Go deeper

A systematic remediation like this is the template for how security work scales: you turn a vulnerability *class* into a repeatable search plus a standard fix, so the next injection someone adds is caught in review by the same grep and fixed the same way. Mature teams bake those searches into CI (a linter or a pattern check that fails the build on `shell=True` or string-built SQL), turning a one-off sweep into a permanent guardrail — the same detection-as-code idea you met in Security Operations, applied to source code.

This is also where "secure by construction" earns its name. After this sweep, the app is not "injection-free because we cleaned the inputs"; it is injection-free because the dangerous operation is structurally impossible in the code that remains. That is a stronger and more durable property than any amount of input filtering, and it is what lets you answer "are we safe from injection?" with evidence (the search returns nothing dangerous; every path is parameterised) rather than hope.

**Think it through:** your sweep and fixes are done and your before/after proves each closed. A week later a teammate adds a new reporting feature with `query = "SELECT ... WHERE region = '" + region + "'"`. What should already be in place so this is caught, and what does that tell you about one-off fixes? *(A CI check (lint/pattern rule) that fails the build on string-built SQL or `shell=True` should already be in place, so the new concatenation is caught in the pull request, not in production — a one-off sweep fixes today's code but does not prevent tomorrow's, so the durable control is the automated guardrail plus code review. The lesson: remediation is not finished when the current bugs are fixed; it is finished when re-introducing the bug is made hard.)*

## Check yourself

1. Why fix injection with a documented search rather than by memory?
2. What is the structural fix for each of: concatenated SQL, `os.system`, a user template?
3. Why is a before/after per point part of the deliverable?
4. Why connect the app to the database as a least-privileged account if the queries are already parameterised?
5. What turns a one-off remediation into a durable defence?

**Answers.**
1. Because the class is only closed when every input-to-interpreter path is fixed, and memory misses helpers, rarely-used endpoints and stored-then-used values; a grep-driven sweep is how you know none was left behind.
2. Parameterised query; `subprocess.run([...])` with no shell; pass the input as data into a fixed template (never render user input as a template).
3. It proves each fix actually holds — the payload that worked before now fails, and normal use still works — so a reviewer can trust the remediation rather than take it on faith.
4. As defence in depth: if a future raw-SQL slip ever reintroduces injection, a restricted account limits the damage (no DROP, no other schemas), so the backstop shrinks the blast radius.
5. Automating the search as a CI guardrail (plus code review), so re-introducing the pattern fails the build — turning a one-off sweep into a permanent prevention.

## Your variation

Describe the CI guardrail you would add so that a future string-built SQL query or `shell=True` is caught in review rather than production — name the pattern it would flag and why that converts your one-off sweep into a durable defence.

## Workplace note

Systematically eliminating a vulnerability class, proving each fix, and leaving a guardrail behind is exactly how application-security engineers make software safe and *keep* it safe. "Secure by construction, with a CI check so it stays that way" is a far stronger statement to a team — and a hiring manager — than "we fixed the injection bugs we found."
