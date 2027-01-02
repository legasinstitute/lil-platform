---
id: m1-sast-dast
lang: en
title: "SAST and DAST: automated security testing"
minutes: 150
outcomes:
  - "Use static analysis (SAST)."
  - "Use dynamic analysis (DAST)."
  - "Interpret and triage findings."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Let the machines find the easy bugs

We cannot hand-review every line of every change for security, and we should not try. Two families of automated tools do a large share of that work for us: **SAST** reads our source code and flags dangerous patterns before we even run it, and **DAST** attacks the running app from the outside like a real attacker would. Neither is magic, and both produce noise — so the skill is not just running them, but reading and triaging what they say.

Your job this week begins with both: run static analysis over the code, run dynamic analysis against the running app, and learn to separate the real findings from the false alarms. By the end you will have scanned a practice app both ways, triaged the results, fixed the real issues, and proven the fixes.

## Before you begin

You need Python 3 and `bandit` (a static analyzer for Python). Install it:

```bash
python3 -m pip install --user bandit
bandit --version
```

You should be comfortable reading a short Python file and running a command. For the dynamic-testing parts you need to be able to run the practice app locally and send requests to it. You do not need a commercial scanner; the concepts transfer directly to tools like OWASP ZAP (DAST) and semgrep or CodeQL (SAST). Keep a scratch file with a deliberately insecure snippet — you will scan it, read the findings, and fix them.

## Concept

Automated security testing comes in two complementary shapes, defined by whether the tool looks at the **code** or at the **running app**.

**SAST — Static Application Security Testing.** The tool reads your source code *without running it* and flags dangerous patterns: injection-prone calls, weak cryptography, hardcoded secrets, unsafe deserialization. Because it sees the code, it can point at the exact file and line, and it runs early — on every commit, before anything is deployed. Its weakness is that it does not know your runtime: it flags code that *looks* dangerous whether or not that path is actually reachable or exploitable, so it produces **false positives** you must triage.

**DAST — Dynamic Application Security Testing.** The tool attacks the *running* application from the outside, with no view of the source — it sends malicious requests (injection payloads, tampered parameters, auth probes) and watches how the app responds. Because it exercises the real, deployed system, a DAST finding is usually a *real, exploitable* issue. Its weaknesses are that it needs a running app, it only tests the paths it can reach, and it cannot tell you the exact line of code at fault — it gives a **false-negative** risk (it misses what it does not reach).

The two are partners, not rivals: SAST is the white-box view from inside the code, DAST the black-box view from outside. Run both.

| Dimension            | SAST (static)                     | DAST (dynamic)                      |
|----------------------|-----------------------------------|-------------------------------------|
| Looks at             | Source code, not running          | Running app, not source             |
| Box                  | White-box (sees the code)         | Black-box (sees responses)          |
| Runs                 | Early — every commit              | Later — against a deployed build    |
| Points to            | Exact file and line               | A URL/endpoint and behaviour        |
| Typical weakness     | False positives (not reachable)   | False negatives (paths not reached) |
| Finds well           | Weak crypto, hardcoded secrets    | Real injection, auth, config bugs   |
| Needs                | Just the code                     | A running instance + test data      |

Why have both, rather than just the better one? Because there is no better one — they see genuinely different things, and the overlap is small. A hardcoded key, a weak hash, an injection-prone string-built query: SAST sees these the instant you type them, at the exact line, on every commit, before the code ever runs — and DAST may never see them if the path is not exercised during the scan. An authentication bypass, a misconfigured security header, a reflected value that only appears when two parameters combine at runtime: DAST sees these in the live app — and SAST, reading static code, may have no way to know the deployed configuration that makes them real. Relying on one is choosing to be blind to an entire half of the problem. The mature position is not "which tool is best" but "run the static view and the dynamic view, because each is the other's blind spot."

Whatever the tool, the output is a list of **findings** you must triage, not a verdict. Each finding carries a **severity** (how bad if real) and a **confidence** (how sure the tool is). You rank by both, plus reachability and exposure, exactly as with dependency findings.

| Severity \ Confidence | High confidence                  | Low confidence                      |
|-----------------------|----------------------------------|-------------------------------------|
| High severity         | Fix now                          | Verify fast, then fix               |
| Low severity          | Fix or suppress with a reason    | Usually noise — suppress, dated     |

## Watch it done

Hawa runs SAST first, over a service with some careless code. Here is the file she is about to scan — three small mistakes that are easy to miss in review but obvious to a tool:

```python
# service.py — the code under test
import subprocess, hashlib
def run(cmd):
    return subprocess.call(cmd, shell=True)          # command-injection risk
def check(pw):
    return hashlib.md5(pw.encode()).hexdigest()      # weak hash for security
PASSWORD = "changeme"                                # hardcoded credential-shaped string
```

She uses `bandit`:

```bash
bandit -q service.py
```

```text
>> Issue: [B602:subprocess_popen_with_shell_equals_true] subprocess call with shell=True identified, security issue.
   Severity: High   Confidence: High
   Location: ./service.py:3:11
>> Issue: [B324:hashlib] Use of weak MD5 hash for security. Consider usedforsecurity=False
   Severity: High   Confidence: High
   Location: ./service.py:5:11
>> Issue: [B105:hardcoded_password_string] Possible hardcoded password: 'changeme'
   Severity: Low   Confidence: Medium
   Location: ./service.py:6:12
```

"Three findings, and the tool ranks them for me," she says. "Two High/High — `shell=True` (a command-injection risk) and MD5 used for security — I fix now. The Low/Medium hardcoded-string flag I check: if it is a real secret, it is serious and belongs in W6.2's flow; if it is a placeholder, I suppress it *with a written reason* so the scan stays quiet without hiding a real one." She fixes the two real issues — dropping the shell and the weak hash:

```python
# BEFORE (flagged)                         # AFTER (fixed)
subprocess.call(cmd, shell=True)           # subprocess.call(["ls", "-l", path])  # no shell
hashlib.md5(pw.encode()).hexdigest()       # (use a password hash: bcrypt/argon2 — W3)
```

She re-runs `bandit` and confirms the High findings are gone. "SAST caught these in seconds, on the code, before anything ran. That is its superpower: early and precise."

Then she runs **DAST** against the *running* app — attacking it from the outside as an attacker would. Conceptually a tool like OWASP ZAP spiders the app and fires payloads; here she shows the same idea as a focused dynamic probe, sending a classic injection payload at a live endpoint and checking the behaviour:

```python
# dynamic probe: does the running endpoint mishandle an injection payload?
import sqlite3, html
def lookup(db, user_id):
    return db.execute("SELECT name FROM users WHERE id=?", (user_id,)).fetchall()

def test_sqli_is_not_exploitable():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users(id INTEGER, name TEXT)")
    db.executemany("INSERT INTO users VALUES(?,?)", [(1, "alice"), (2, "bob")])
    rows = lookup(db, "1 OR 1=1")          # injection attempt as input
    assert rows == [], f"SQLi returned rows: {rows}"
    return "sqli blocked"

print(test_sqli_is_not_exploitable())
```

```text
sqli blocked
```

"DAST is this, at scale and from outside: throw attack inputs at the real app and see whether it misbehaves. A finding here means something is *actually exploitable*, not just suspicious-looking — which is why DAST findings usually jump the queue." She captures any real XSS the same way, confirming the running app encodes output:

```python
def test_xss_is_encoded():
    out = "<div>" + html.escape("<script>alert(1)</script>") + "</div>"
    assert "<script>" not in out and "&lt;script&gt;" in out
    return "xss encoded"
print(test_xss_is_encoded())
```

```text
xss encoded
```

She runs these as part of the test suite, so they pass or fail like any other test:

```bash
python3 -m pytest tests/security/ -q
```

```text
..                                                                       [100%]
2 passed in 0.01s
```

"SAST on the code, DAST on the running app, triage both by severity and confidence, fix the real ones, suppress noise with a reason. Two angles on the same app, and together they cover far more than either alone."

## Lab

You will test the practice app both ways and triage the results.

1. **SAST.** Run `bandit` (or the app's static analyzer) over the source. Record every finding with its severity, confidence, and location.
2. **DAST.** Run the app and test it dynamically — either with a DAST tool (e.g. OWASP ZAP) or with focused dynamic probes that send attack payloads (injection, XSS, auth) at its endpoints and check the responses.
3. **Triage.** For each finding, decide: real (fix), false positive (suppress with a written, dated reason), or needs-investigation. Rank by severity × confidence, adjusted for reachability and exposure.
4. **Fix.** Remediate the real findings. Re-run both tools to confirm the High findings are gone.
5. **Prove and commit.** Keep the before/after scan output as evidence and commit. In your note, explain in your own words why SAST and DAST find *different* classes of bug and why you need both.

**Try it yourself:** put `subprocess.call(cmd, shell=True)` and `hashlib.md5(...)` in a scratch file, run `bandit` on it, and read how it ranks them. Fix them and watch the High findings disappear. One round of this makes the real audit feel routine.

## Common mistakes

- **Treating every finding as a bug.** SAST especially produces false positives. Triage by severity and confidence; verify before you fix or suppress.
- **Suppressing without a reason.** A silent suppression is indistinguishable from a missed bug. Always record *why* and *when* you suppressed.
- **Running only SAST.** Static analysis misses runtime and configuration issues. Without DAST you never see what is actually exploitable.
- **Running only DAST.** Dynamic testing misses code it never reaches and cannot point at the line. Without SAST you lose early, precise coverage.
- **Ignoring low-confidence High-severity findings.** "The tool isn't sure" plus "would be bad if real" means *verify fast*, not ignore.
- **Scanning once.** A scan at launch says nothing about the code you merge next week. Automate both (next lesson).

## Go deeper

Between the two classic families sit newer ones. **IAST** (Interactive Application Security Testing) instruments the running app so it sees both the code path *and* the live request — combining SAST's precision with DAST's reality. **SCA** (last week) is a third automated pillar aimed specifically at dependencies. A mature pipeline runs SAST, DAST, SCA, and secret scanning together, each covering what the others miss.

False positives are not a flaw to resent but a property to manage. A static tool must flag anything that *could* be dangerous, because it cannot prove your runtime; that caution is what lets it run on every commit without missing real bugs. The professional response is a triage discipline — verify, fix or suppress-with-reason, and tune the tool's rules over time — so the signal stays high and the team keeps trusting the scan. A scanner the team has learned to ignore is worse than no scanner.

It helps to know, roughly, *how* each mode works, because it explains what each can and cannot see. A SAST tool parses your source into a structured form (an abstract syntax tree) and then looks for dangerous shapes in it — a call to a shell with a variable argument, a known-weak hash function, a string literal assigned to a password-named variable. The more advanced ones follow *data flow*: tracing whether untrusted input can reach a dangerous sink. Because it works on the code's structure, SAST is precise about *where* but blind to *whether it runs*. A DAST tool does the opposite: it *spiders* the running app to find endpoints, then *fuzzes* them — sending crafted and malformed inputs and watching for error leaks, reflected payloads, auth bypasses, and telltale responses. Because it works on behaviour, DAST is sure about *whether it is exploitable* but vague about *where in the code* the fault lives.

Suppressing a finding should be explicit and justified. Most tools support an inline marker — in `bandit`, a `# nosec` comment with the rule ID and a reason — so the suppression is visible in the code and reviewable:

```python
# vetted: fixed argument list, no user input, reviewed 2027-01-02
subprocess.call(["ls", "-l", path])  # nosec B603 - static args, no shell
```

The reason and date matter as much as the marker: a bare `# nosec` hides a bug just as effectively as a real fix removes one, and only the comment tells a future reader which happened.

Tools worth knowing by name: **bandit** and **semgrep** and **CodeQL** for SAST across languages; **OWASP ZAP** and **Burp Suite** for DAST. You do not need to master all of them; you need to understand the two modes — reading the code versus attacking the running app — because that distinction, not any single tool, is what makes your coverage complete.

A closing caution keeps all of this in proportion: automated testing is a floor, not a ceiling. SAST and DAST find the *known shapes* of vulnerability — the patterns their rules encode and the payloads their fuzzers carry. They are superb at stopping the routine, repeated mistakes that make up the bulk of real-world bugs, and that alone is worth enormous effort. But they do not understand what your application is *for*, so the cleverest and most damaging flaws — the ones in business logic, the ones that chain several small issues into one big one — sit outside their reach by design. Treating a clean SAST and DAST run as "the app is secure" is the single most common misreading of these tools. The correct reading is narrower and more useful: "the app is free of the known patterns these tools check, on the paths they reached." That is a real and valuable statement. It is just not the same as "secure," which is why the next lesson adds a pipeline to run these continuously, and the project after it adds the human testing they cannot replace.

## Check yourself

1. What is the core difference between SAST and DAST? **Answer:** SAST reads the source code without running it (white-box, early, points to the line); DAST attacks the running app from the outside (black-box, later, finds real exploitable behaviour).
2. Why does SAST produce false positives? **Answer:** It flags patterns that *look* dangerous without knowing your runtime, so it cannot always tell whether a flagged path is actually reachable or exploitable.
3. Why is a DAST finding usually higher priority than a SAST one? **Answer:** DAST exercises the real running app, so a finding is typically a genuinely exploitable issue rather than a suspicious-looking pattern.
4. You suppress a low-severity false positive. What must you also do? **Answer:** Record a written, dated reason, so the suppression is distinguishable from a missed bug and can be revisited.
5. Why run both SAST and DAST? **Answer:** They find different classes of bug — SAST catches code-level patterns early and precisely; DAST catches runtime, config, and reachability issues. Each misses what the other sees.

## Your variation

Take one real finding from your SAST run and one from your DAST run, and write a short paragraph contrasting them: what each tool saw, why it saw it, and what the other tool would have missed. Commit it with your fixes.

## Workplace note

SAST and DAST are the workhorses of automated application security, and knowing how to run them *and triage them* is a core, everyday skill. The value is not in producing a long list of findings — any tool does that — but in turning that list into action: ranking by severity and confidence, separating real bugs from noise, fixing what matters, and keeping the scan trusted. An engineer who treats scanner output as a conversation to be triaged rather than a verdict to be feared, and who understands why the static and dynamic views are both necessary, is doing security testing the way real teams do it. The triage judgement in particular — the ability to look at forty findings and quickly say "these three are real and urgent, these thirty-five are noise we suppress with a reason, these two need a closer look" — is what distinguishes someone who *owns* a scanner from someone who is *owned by* it. That judgement is learned by doing exactly what this lab asks: running the tools on real code, being wrong sometimes about what is a false positive, and building the instinct for where the genuine risk lives.
