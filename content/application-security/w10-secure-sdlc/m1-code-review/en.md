---
id: m1-code-review
lang: en
title: "Secure code review"
minutes: 150
outcomes:
  - "Review code for security."
  - "Find vulnerabilities by reading code."
  - "Give actionable review feedback."
kit: "lil-application-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Hawa Jalloh, Application Security Lead
**Subject:** Catch it in review

Automated scanners (W8) find the patterns their rules encode. A human reading the code finds the rest — the missing authorization check, the trust placed in the wrong input, the logic that is subtly wrong in a way no tool models. Secure code review is where a second pair of eyes, looking specifically for security, catches the bugs before they merge. It is cheap, it is effective, and it is a skill you can get genuinely good at.

Your job this week begins with reviewing code for security: reading a change with an attacker's eye, finding vulnerabilities by following untrusted input and checking every trust boundary, and giving feedback the author can actually act on. By the end you will review real code, find its flaws, and write the comments that get them fixed.

## Before you begin

You need to be able to read short Python snippets and to reason about where data comes from and where it goes. No special tools are required — secure review is done in the same place as any code review, reading a diff. It pairs with the automated checks from W8: the scanners handle the known patterns at scale, and you, the reviewer, handle what they miss. Think of this lesson as teaching the human half of that partnership.

It helps to have the earlier weeks fresh, because secure review is largely *looking for the specific bugs you already know*: injection (W2), broken auth (W3), broken access control (W4), client-side issues (W5), crypto misuse and exposed secrets (W6), and vulnerable dependencies (W7). Review is where all of that knowledge is applied to real, unfamiliar code.

## Concept

Secure code review is a normal code review with a security lens added. The reviewer reads the change asking not only "is this correct and clear?" but "how could this be abused?" A repeatable pass makes it effective rather than hit-or-miss:

```text
secure review pass
1. understand what the change does (read the description + the diff)
2. follow every untrusted input from its source to its sinks
3. at each handler, check authentication AND per-object authorization
4. walk the catalogue (injection, crypto, secrets, deps, errors, validation)
5. confirm impact where you can; write specific, kind, fix-oriented comments
```

Three habits make it effective.

**Follow the untrusted input.** Most vulnerabilities are untrusted data reaching a dangerous place. So you trace it: where does input enter (request parameters, headers, uploads, external APIs)? Where does it go (a SQL query, an HTML response, a shell command, a file path, a deserializer)? Every path from a *source* of untrusted input to a dangerous *sink* is a place to check that the data is validated, escaped, or parameterised. This single habit finds most injection and a lot else.

**Check every trust boundary for authz and authn.** At each handler, ask: is the caller authenticated? Is this specific action authorised *for this specific object*? A handler that fetches a record by ID but never checks the record belongs to the caller is the IDOR of W4, and it is invisible unless you look for the *absent* check. Missing checks are the hardest bug to see, because there is nothing on the screen — you have to notice what is not there.

**Know the catalogue.** You find fastest what you can name. A mental checklist of the vulnerability classes — mapped to the weeks of this course — turns "read and hope" into "read and verify each category."

| Review for…          | Look for                                        | From |
|----------------------|-------------------------------------------------|------|
| Injection            | String-built SQL / shell / HTML from input      | W2   |
| Broken auth          | Weak session handling, missing login checks     | W3   |
| Broken access control| Missing per-object ownership/role checks (IDOR) | W4   |
| Client-side          | Unescaped output, missing CSRF protection       | W5   |
| Crypto misuse        | Weak algorithms, ECB, reused nonce, MD5 for pw  | W6   |
| Hardcoded secrets    | Keys/passwords in the diff                      | W6   |
| Vulnerable deps      | New/changed dependency versions                 | W7   |
| Bad error handling   | Leaky errors; fail-open on exceptions           | W9   |
| Missing validation   | Input used without bounds/type/format checks    | all  |

It helps to hold the *sources* and *sinks* in mind as two short lists, because injection is always a source reaching a sink unsafely:

```text
sources (untrusted input)        sinks (dangerous destinations)
- request params / body / query  - SQL query            (-> injection)
- headers, cookies               - shell command        (-> command injection)
- uploaded files / filenames     - HTML response        (-> XSS)
- external API responses         - file path            (-> path traversal)
- anything from the client       - deserializer / eval  (-> RCE)
```

A shared **severity convention** keeps review comments consistent and helps authors triage what to fix first:

```text
severity tags for review comments
High   : exploitable now, real impact (injection, auth bypass, IDOR, secret)
Medium : exploitable with conditions, or defence-in-depth gap
Low    : hardening / best-practice; fix when convenient
Nit    : style/clarity, not security — clearly marked as optional
```

Finding the bug is half the job; the other half is **feedback the author acts on**. A good review comment is specific (points at the line), explains the risk (what an attacker could do), gives or suggests the fix, and is kind (reviews the code, not the person). A comment that just says "this is insecure" helps nobody.

| Feedback quality     | Weak comment                      | Strong comment                                      |
|----------------------|-----------------------------------|-----------------------------------------------------|
| Specificity          | "SQL looks risky"                 | "line 12 builds SQL from `q`; use a parameter"      |
| Risk explained       | "fix this"                        | "an attacker can read all rows via `' OR '1'='1`"   |
| Fix offered          | "do it properly"                  | "pass `(q,)` as a parameter instead of `%`"         |
| Tone                 | "who wrote this?"                 | "nice feature — one security fix before merge:"     |

## Watch it done

Hawa reviews a pull request that adds a note-search endpoint and a note-fetch endpoint. She reads it with the input-following habit first. Here is the change:

```python
# the diff under review
def search(q):
    return db.execute("SELECT body FROM notes WHERE body='%s'" % q).fetchall()   # line 12

def get_note(note_id, user):
    return db.execute("SELECT body FROM notes WHERE id=?", (note_id,)).fetchall() # line 16
```

"Following the input," she says. "`q` comes straight from the request and is built into SQL with `%` on line 12 — that is injection. Let me confirm the impact before I comment." She checks the exploit in her head and against a scratch copy:

```text
search("x' OR '1'='1")  -> 2 rows returned   (the whole table leaks)
```

Then the authorization habit on the second handler: "`get_note` fetches by `id` but the query never uses `user` — there is no ownership check. Any logged-in user can read any note by guessing the ID. That is IDOR, and the bug is the *missing* `AND owner=?`." She confirms:

```text
get_note(1, "bob")  -> returns alice's note   (no ownership enforced)
```

She writes two review comments — specific, risk-explained, fix-offered, kind:

```text
line 12 — Security (High): this builds SQL from `q` with `%`, so
`q = "x' OR '1'='1"` returns every row. Please use a parameter:
    db.execute("SELECT body FROM notes WHERE body=?", (q,))

line 16 — Security (High): get_note doesn't check ownership, so any
user can read any note by ID (IDOR). Add the owner check:
    "SELECT body FROM notes WHERE id=? AND owner=?", (note_id, user)
Nice endpoint otherwise — just these two before merge.
```

The author pushes the fixes, and Hawa verifies them against the same probes:

```python
def search(q):
    return db.execute("SELECT body FROM notes WHERE body=?", (q,)).fetchall()
def get_note(note_id, user):
    return db.execute("SELECT body FROM notes WHERE id=? AND owner=?",
                      (note_id, user)).fetchall()
```

```text
search("x' OR '1'='1")  -> 0 rows      (injection closed)
get_note(1, "bob")      -> []          (ownership enforced)
```

A second change in the same pull request adds a config helper and an authorization guard. She spots two more issues — a hardcoded credential and a fail-open error path:

```python
# also under review
DB_PASSWORD = "changeme"                      # line 30
def can_edit(user, doc):
    try:
        return policy.allows(user, doc)
    except Exception:
        return True                           # line 35
```

"Line 30 is a hardcoded credential — even a placeholder trains a bad habit and a real one would be a breach; it belongs in the secrets manager (W6). Line 35 fails *open*: if the policy service errors, everyone is allowed. That is backwards — it must fail closed." Her comments:

```text
line 30 — Security (High): credential in source. Load from the secrets
manager instead; never commit secrets (they persist in git history).

line 35 — Security (High): this fails OPEN — a policy-service error grants
access to everyone. Fail closed:
    except Exception:
        return False
```

The fixed version:

```python
import os
DB_PASSWORD = os.environ["DB_PASSWORD"]       # injected, not committed
def can_edit(user, doc):
    try:
        return policy.allows(user, doc)
    except Exception:
        return False                           # fail closed: deny on error
```

"Two real, high-severity bugs in the first change and two more in the second — some a scanner might flag, some (the missing ownership check, the fail-open default) it probably would not, because the flaw is an *absent* or *inverted* decision. I found them by following the input, checking the trust boundary, and knowing the catalogue — confirmed the impact, and gave the author exactly what they needed to fix each one. That is secure review."

## Lab

You will review code for security and write actionable feedback.

1. **Get a change to review.** Use a real pull request, a diff from the practice app, or a provided snippet with planted flaws.
2. **Follow the input.** Trace every source of untrusted input to its sinks. Flag any path where input reaches SQL, HTML, a shell, a file path, or a deserializer without validation/escaping/parameterisation.
3. **Check the boundaries.** For each handler, verify authentication and per-object authorization. Note every *missing* check — especially ownership checks on fetch/update/delete by ID.
4. **Walk the catalogue.** Go through the review table and check each category against the change (crypto, secrets, dependency changes, error handling, validation).
5. **Write the feedback.** For each finding, write a comment that is specific, explains the risk, offers the fix, and is kind — tagged with a severity. Confirm impact where you can. In your note, give one example of a bug you found that a scanner would likely have missed and explain why.

**Try it yourself:** take the `get_note` example and, before reading further, say what is wrong with it. If you spotted the missing `AND owner=?` — the check that is *not there* — you are already reviewing for access control, which is the hardest and most valuable review skill.

## Common mistakes

- **Reviewing only for correctness.** "Does it work?" misses "can it be abused?" Add the security lens explicitly.
- **Missing the absent check.** The most dangerous bugs are missing authorization and validation — there is nothing on screen to catch your eye, so you must look for what *should* be there and is not.
- **Not following the input.** Skimming for scary-looking lines misses injection that hides in ordinary-looking string building. Trace source to sink.
- **Vague feedback.** "This is insecure" gives the author nothing. Point at the line, explain the risk, offer the fix.
- **Harsh feedback.** Reviewing the person, not the code, makes people defensive and worse at security, not better. Be kind and specific.
- **Rubber-stamping.** "LGTM" on a change you did not actually read for security is worse than no review — it launders risk as approved.

## Go deeper

Secure review and automated scanning are partners, not substitutes, and knowing the division of labour makes you efficient. Let the scanners (W8) carry the repetitive, pattern-based load — they never tire and they run on every commit — so that your scarce human attention goes where tools are weak: business logic, missing authorization, trust decisions, and the subtle misuse of an API that is individually fine. A reviewer who re-does the scanner's job by eye is wasting the rarest resource in the room; a reviewer who focuses on what only a human can see is irreplaceable.

The single highest-value review skill is spotting the **missing** control, and it is worth practising deliberately because it runs against how we read. We naturally evaluate what is present — is this line correct? — and glide over what is absent. Security review inverts that: for every fetch-by-ID, the question is "where is the ownership check?"; for every sensitive action, "where is the authorization?"; for every external input, "where is the validation?" Training yourself to feel the absence — to notice that the check you expected is not there — is what separates a reviewer who catches IDOR from one who approves it.

Finally, review culture matters as much as review skill. Teams that review well treat security findings as normal, blameless parts of the craft — everyone writes the occasional injection bug, and catching it in review is a success, not an embarrassment. When feedback is specific, kind, and educational, authors learn the patterns and write more securely next time, so the whole team's baseline rises. When feedback is rare, vague, or harsh, review becomes theatre and the bugs sail through. The reviewer's job is not only to catch this bug but to make the next one less likely.

There is a rhythm worth naming for reviewing large or unfamiliar changes, because security review can feel overwhelming when a diff is big. Resist the urge to read top to bottom once and approve. Instead, make multiple focused passes: one pass following input, one pass checking authorization at every handler, one pass scanning for crypto and secrets, one pass on dependency and config changes. Each pass is fast because it is looking for one thing, and together they are far more thorough than a single reading that tries to hold every category in mind at once. This is the same principle as STRIDE in threat modeling — a checklist applied deliberately beats unaided vigilance — and it is why experienced reviewers are not necessarily faster readers but more *systematic* ones.

It is also worth being honest about the limits of review, so you neither over-trust nor under-value it. A reviewer sees the change, not the whole system, and usually under time pressure; they will miss things, especially subtle logic flaws that require running the code or deep domain knowledge. That is fine, because review is one layer among several — the scanners caught the easy patterns before it, the tests will catch regressions after it, and a later pen test may catch what all of them missed. The reviewer's job is not to be a perfect oracle but to apply human judgement where tools are blind, catch the clear and the serious, and raise the team's baseline one comment at a time. Calibrated that way, review is one of the best returns on time in all of application security; treated as a guarantee, it gives false comfort. Knowing the difference is part of reviewing well.

## Check yourself

1. What is the single most useful habit for finding injection in review? **Answer:** Follow the untrusted input — trace every source of input to its sinks (SQL, HTML, shell, file path) and check it is validated/escaped/parameterised on every path.
2. Why are missing-authorization bugs the hardest to spot? **Answer:** There is nothing on the screen — the bug is an *absent* check, so you must notice what should be there and is not, rather than react to something present.
3. What makes a review comment actionable? **Answer:** It is specific (points at the line), explains the risk (what an attacker could do), offers the fix, and is kind.
4. How does secure review divide labour with automated scanning? **Answer:** Scanners handle repetitive known patterns at scale on every commit; the human reviewer focuses on what tools miss — business logic, missing authorization, trust decisions, subtle API misuse.
5. Why does review tone matter for security outcomes? **Answer:** Kind, specific, educational feedback teaches authors the patterns and raises the team's baseline; harsh or vague feedback makes review theatre and lets bugs through.

## Your variation

Write a one-page personal "secure review checklist" in your own words — the categories you will check on every review and the one question you will ask for each. Use it on a real review and note which item caught something. Commit it with your review.

## Workplace note

Secure code review is one of the most valuable and most human skills in application security: it catches the bugs scanners miss, it catches them before they merge, and it teaches the whole team as a side effect. An engineer who can read an unfamiliar change, follow its untrusted input, notice the authorization check that is not there, confirm the impact, and write feedback the author gladly acts on is doing the work that most directly raises a codebase's security — and doing it in a way that makes colleagues better rather than defensive. It needs no tools and no budget, only knowledge of the vulnerability classes and the discipline to look for each one, including the ones that are invisible because they are missing. And because every review is also a small act of teaching, a strong reviewer slowly lifts everyone around them — which is why the skill compounds in value the longer you practise it on a team, and why strong reviewers are trusted far beyond the changes they personally touch. Few security investments repay their cost as reliably as a reviewer who knows what to look for.
