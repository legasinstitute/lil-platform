---
id: m1-vuln-mindset
lang: en
title: "The security mindset: trust boundaries and attacker thinking"
minutes: 120
outcomes:
  - "Think about software as both an attacker and a defender, and explain why that dual view finds bugs."
  - "Identify trust boundaries and untrusted-input entry points in a real application."
  - "Explain why most vulnerabilities trace back to misplaced trust."
  - "Turn an attack-surface map into concrete defensive requirements."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh, Application Security lead
**Subject:** Learn to see the weak points

Securing software starts with seeing where it can go wrong. Before you can fix a vulnerability you have to notice it, and noticing is a trained habit: where does untrusted data enter, where do trust boundaries lie, what would an attacker try? Learn that mindset and apply it to map the weak points of a practice KFL app. This is defensive work — you think like an attacker so you can build like an engineer who is one step ahead.

## Before you begin

You need a practice application you fully control — the kit provides a small KFL web app (a customer portal with a login, a profile page, a file upload and a JSON API) plus its source. You will only ever test software you own or are explicitly authorised to test; that rule is absolute and it is where professional application security begins.

```console
$ git clone $KIT/kfl-practice-app && cd kfl-practice-app
$ ls
app.py  templates/  uploads/  db.sqlite  README.md
$ grep -rn "request." app.py | head     # every place user input enters the code
app.py:41:    username = request.form['username']
app.py:88:    avatar = request.files['avatar']
```

The one idea to hold: **almost every vulnerability is misplaced trust — code treating something it did not control as if it were safe.** Untrusted data (a form field, an uploaded file, a URL parameter, even a value read back from your own database that started life as user input) crosses a *trust boundary* into code that assumes it is well-formed and benign. The security mindset is the habit of finding those boundaries and asking, at each one, "what if this input is hostile?" Do that systematically and you produce an attack-surface map — the list of every place an attacker can push on your app — which is the starting point for every defence in this course.

## Concept

Most vulnerabilities come from one root cause: **trusting input or actors you should not**. The mindset is a set of questions you ask at every point in a system.

### The three questions

| Question | What you are looking for |
|---|---|
| Where does untrusted data enter? | form fields, query strings, headers, cookies, uploaded files, API bodies, third-party callbacks, **and stored data that began as user input** |
| Where are the trust boundaries? | browser ↔ server, one service ↔ another, one user ↔ another user's data, your app ↔ a library or external API |
| What would an attacker try at each? | inject code, read or change data they should not, impersonate someone, crash or overload the system |

### Trust boundaries

A **trust boundary** is a line where data or control passes between parties with different levels of trust. The classic one is the browser–server boundary: anything the browser sends — form values, hidden fields, cookies, headers — is attacker-controlled, because the attacker *is* the browser and can send whatever they like. Validation and authorization must happen on the **server side** of that boundary, never only in client-side JavaScript, which the attacker simply skips.

The subtlest boundary is inside your own system: data you stored earlier, which originated as user input, is still tainted when you read it back. A username saved at signup and later shown on a profile page is untrusted at *display* time too — forgetting that is how stored cross-site scripting happens.

### Why vulnerabilities happen

Look at the same line of code through both lenses. A developer sees:

```python
username = request.form['username']
query = "SELECT * FROM users WHERE name = '" + username + "'"
```

"Get the username and look it up." An attacker sees: "`username` is mine to control, and it is being pasted straight into a SQL string — I will send `' OR '1'='1` and change what the query means." Same line, two readings. The defender who can hold both readings at once is the one who writes the parameterized version instead (Week 2).

### This is defensive work

You learn to think like an attacker for one reason: to find and close gaps in your *own* software before attackers do. Everything in this course is done on a practice app you control. Thinking about abuse is not the same as committing it — it is the engineering discipline that produces software which holds up.

## Watch it done

Hawa takes the KFL portal and walks its trust boundaries out loud, building a map as she goes:

| Entry point | Boundary crossed | Attacker goal | Defence (course week) |
|---|---|---|---|
| login form `username`/`password` | browser → server | inject SQL, bypass auth | parameterized queries (W2), auth (W3) |
| profile page showing a stored name | database → page | stored XSS | output encoding (W5) |
| `GET /api/orders?id=...` | one user → another's data | read others' orders (IDOR) | authorization checks (W4) |
| avatar upload | browser → server/filesystem | upload a web shell | type/size checks, safe storage (W2/W6) |
| a library in `requirements.txt` | your app → third-party code | known CVE in a dependency | dependency scanning (W7) |

"You cannot defend what you cannot see," she says. "We think like an attacker so we can build like an engineer who is one step ahead — and the map is how we make sure we did not miss a door."

## Lab

The kit provides the practice KFL app (`kfl-practice-app`) and its source — an app you control.

1. **Map untrusted input.** Find every place user-controlled data enters the code (`grep` for `request.`, plus uploaded files, headers and cookies).
2. **Identify the trust boundaries** (browser/server, user/other user's data, service/service, app/dependency).
3. **For each entry point**, note what an attacker would try and what the defence is.
4. **Commit `attack-surface-map.md`** — a trust-boundary / attack-surface map with a defensive note per entry point. This is portfolio piece #1.
5. Work in Git, committing as you go, and push with a short note on what you found.

**Try it yourself:** pick the one entry point on your map that you were tempted to mark "trusted" or "internal" — an admin-only field, a value from your own database, a header your frontend sets. Write two sentences on how an attacker could still reach or forge it. The entry point you *almost* left off the map is usually the one a real attacker uses.

## Common mistakes

- Validating only in the browser. Client-side checks are a usability nicety; the attacker sends raw requests that never run your JavaScript, so every check must exist on the server.
- Treating stored data as safe. A value that came from a user is untrusted forever, including when you read it back from your own database — that is stored XSS waiting to happen.
- Mapping only the obvious form fields. Headers, cookies, the URL, the request body, file names and file *contents* are all attacker-controlled; a map that stops at visible form inputs misses most of the surface.
- Trusting "internal" callers. A service-to-service call, an admin API, or a request "from our frontend" can be forged; internal is a network fact, not a trust guarantee.
- Confusing the mindset with attacking. You map and test only software you own or are authorised to test — the skill is defensive, and using it against others' systems is both wrong and illegal.

## Go deeper

The security mindset has deep roots: Saltzer and Schroeder's 1975 protection principles already named ideas you will use all course — **fail-safe defaults** (deny unless explicitly allowed), **complete mediation** (check every access, every time), **least privilege** (give each part only the power it needs), and **economy of mechanism** (simple systems have fewer places to hide bugs). Every OWASP Top 10 category is, at bottom, one of these principles violated.

Threat modelling is the formal version of the walk Hawa did. A common lightweight method asks four questions about a system: what are we building, what can go wrong, what are we going to do about it, and did we do a good job? The attack-surface map you build in this lab is the raw material for "what can go wrong," and the defensive notes are the start of "what we will do about it." Mature teams do this *before* writing code — the cheapest vulnerability to fix is the one designed out.

**Think it through:** your map lists the login form as an entry point and you note "defence: validate the username." Is that enough? *(No — "validate" is too vague to be a defence, and it hides a trap: for SQL injection the fix is not to filter the username but to never build the query by string concatenation at all (parameterized queries), because any filter you write can be bypassed. "Validate" should be replaced by a specific, named control per threat: parameterized queries for injection, server-side authorization for IDOR, output encoding for XSS. A map whose defences are all "validate input" has not actually done the thinking.)*

## Check yourself

1. What is the single most common root cause of vulnerabilities?
2. What is a trust boundary, and why is the browser–server one special?
3. Why is a value read back from your own database still untrusted?
4. Why must validation and authorization happen server-side?
5. Why does a defender deliberately learn to think like an attacker?

**Answers.**
1. Misplaced trust — treating untrusted input or actors as if they were safe; most vulnerabilities trace back to it.
2. A line where data or control passes between parties of different trust; the browser–server boundary is special because everything from the browser is fully attacker-controlled (the attacker is the browser), so the server can trust none of it.
3. Because the value originated as user input, so it is tainted; reading it back does not sanitize it, which is why displaying a stored username unescaped causes stored XSS.
4. Because the attacker controls the client and can send requests that never execute your client-side code, so any check that lives only in the browser is simply skipped.
5. To find and fix the weaknesses in their own software before attackers exploit them — anticipating abuse is how you build software that holds up.

## Your variation

Add to your map one example of a source you were treating as "trusted" that should not be fully trusted — data from your own database that originated as user input, a header your frontend sets, or an internal service call — and write the specific defence (not "validate") that the trust boundary actually requires.

## Workplace note

The security mindset — seeing untrusted input and trust boundaries — is the foundation of all application security, and it is what interviewers probe when they ask you to "find the bugs in this code." Engineers who have it design software that resists attack; those who do not ship the vulnerabilities attackers live on. The attack-surface map you built is both a real deliverable and the template for how you will approach every system you are ever asked to secure.
