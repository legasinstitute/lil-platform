---
id: m1-sqli
lang: en
title: "SQL injection: understand it to defend it"
minutes: 150
outcomes:
  - "Explain how SQL injection works as data becoming code."
  - "Identify the vulnerable concatenation pattern in real code."
  - "Fix it permanently with parameterised queries, and explain why escaping is not enough."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Defend against the classic vulnerability

SQL injection has been breaching databases for decades and still does. Understand how it happens — build the vulnerable pattern in your practice app and see exactly why it fails — then fix it properly with parameterised queries, the correct and permanent defence. You are learning the attack only so you can write the fix with understanding, not by copying.

## Before you begin

You work in your practice app with a small database you control. The examples below use Python and SQLite, but the principle is identical in every language and database.

```console
$ python3
>>> import sqlite3
>>> db = sqlite3.connect(":memory:")
>>> db.execute("CREATE TABLE users(name TEXT, role TEXT)")
>>> db.executemany("INSERT INTO users VALUES(?,?)", [("alice","user"),("admin","admin")])
```

The one idea to hold: **SQL injection is data becoming code — and the permanent fix is to keep them apart by construction, not to clean the data by hand.** When you build a query by pasting user input into a string, the input can contain SQL syntax that changes what the query *means*; a login check becomes "return every row." Escaping or filtering the input is a losing game of trying to out-think every trick. Parameterised queries (prepared statements) win instead by design: the query text is fixed and sent separately from the values, so user input is only ever treated as data and can never be parsed as SQL. Understand that distinction and you can defend every database-backed app you ever write.

## Concept

**SQL injection** happens when untrusted input is concatenated into a SQL query, so crafted input changes the query's structure. The root cause is **mixing data (user input) with code (the query)**.

### The vulnerable pattern

```python
def login(name):
    q = "SELECT * FROM users WHERE name = '" + name + "'"   # VULNERABLE
    return db.execute(q).fetchall()
```

With a normal name it works. With `name = "x' OR '1'='1"` the query becomes:

```sql
SELECT * FROM users WHERE name = 'x' OR '1'='1'   -- always true -> returns EVERY row
```

The input's `'` closed the string and `OR '1'='1'` rewrote the logic. Run against the table above, the normal call returns one row; the injected call returns **all** rows — the attacker has bypassed the lookup entirely. Worse payloads read other tables (`UNION SELECT`), change data, or, on some stacks, run commands.

### The permanent fix: parameterise

```python
def login(name):
    return db.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()   # SAFE
```

Here the query text (`… WHERE name = ?`) is fixed and compiled *before* the value is supplied; the value travels separately and is bound as data. Now the same injection attempt returns **nothing** — the database looks for a user literally named `x' OR '1'='1`, finds none, and the attacker's SQL is inert because it was never parsed as SQL.

| Call | Vulnerable (concat) | Parameterised |
|---|---|---|
| `login("alice")` | 1 row (alice) | 1 row (alice) |
| `login("x' OR '1'='1")` | **every row** (bypass) | **0 rows** (input is just data) |

### Why not escape or filter?

Hand-written escaping (doubling quotes, stripping keywords) is fragile: encodings, comment tricks (`--`, `/* */`), and database-specific syntax give endless bypasses, and one forgotten spot reopens the hole. Parameterisation removes the entire class of bug in one move, everywhere it is used, which is why it is *the* fix, not a mitigation.

## Watch it done

Hawa shows the concatenated query in the practice app and types `' OR '1'='1` into the username box — the app logs her in as the first user without a password, because the query now returns every row. "Data became code," she says. Then she rewrites the call as a parameterised query and tries the same input: nothing happens, the login fails, because the database now searches for a user with that literal name. "Don't filter, separate. Data stays data. Parameterised queries make injection impossible by construction, not just unlikely — and they are usually *simpler* code than the string you were building."

## Lab

1. In your practice app, **identify** the SQL-injection-vulnerable pattern (input concatenated into a query).
2. **Explain** why it is exploitable — show the query the injection produces and what it returns.
3. **Fix it** with parameterised queries / prepared statements.
4. **Verify** the fix: the injection that worked before now returns nothing; normal use still works. Commit with an explanation of why parameterisation is the correct defence.

**Try it yourself:** before fixing, feed the vulnerable query three inputs — a normal name, `' OR '1'='1`, and `'; DROP TABLE users;--` — and write down what each produces. Then apply the parameterised version and feed it the same three. Seeing the attack payloads become inert *data* is the moment the fix stops being a rule you follow and becomes a thing you understand.

## Common mistakes

- "Fixing" by stripping quotes or keywords. Every hand-written filter has bypasses (encodings, comments, alternate syntax); it is a treadmill, not a fix.
- Parameterising some queries but not all. One concatenated query anywhere reopens the class; the fix must be everywhere the database is touched.
- Building table or column names from input. Parameters bind *values*, not identifiers; if you must choose a table/column from input, validate it against an allow-list — you cannot parameterise it.
- Trusting an ORM blindly. ORMs parameterise by default, but raw-SQL escape hatches and string-built `WHERE` clauses reintroduce the bug; the principle still applies.
- Assuming stored procedures are automatically safe. A stored procedure that itself concatenates input into dynamic SQL is just as vulnerable; it is parameterisation, not the wrapper, that protects.

## Go deeper

The data-versus-code separation is the same idea that will recur for every injection type in the next mission — command injection (input into a shell), template injection, LDAP, XSS (input into HTML). SQL injection is simply the most famous member of the family, and once you hold the principle ("never let untrusted input be parsed as code by an interpreter") you recognise all of them.

Parameterisation also interacts with least privilege: even a perfectly parameterised app should connect to its database as an account that can only do what it needs (no `DROP`, no access to other schemas), so that *if* an injection ever slips through a raw-SQL corner, the blast radius is limited. Defence in depth means the parameterised query is the wall and the restricted DB account is the moat — you build both.

**Think it through:** a developer says "we are safe from SQLi because our input validation rejects apostrophes." Why is that both fragile and a symptom of the wrong model? *(Fragile: plenty of injection needs no apostrophe (numeric contexts like `id=1 OR 1=1`, or different quoting), and rejecting apostrophes also breaks legitimate data like the name O'Brien. Wrong model: it is still trying to clean data so it is safe to paste into code, which is the losing approach — the right model is to never paste input into the query at all, via parameterisation, after which apostrophes are simply ordinary characters in a name and need no special handling.)*

## Check yourself

1. In one sentence, what is the root cause of SQL injection?
2. What does the input `' OR '1'='1` do to a concatenated `WHERE name = '…'` query?
3. Why does a parameterised query make that same input harmless?
4. Why is hand-written escaping a poor defence compared to parameterisation?
5. You need to let users choose which column to sort by. Can you parameterise that, and if not, what do you do?

**Answers.**
1. Mixing data (untrusted input) with code (the query), so input can change the query's meaning.
2. It closes the string and adds an always-true condition, so the query returns every row — bypassing the intended lookup/login.
3. Because the query text is fixed and compiled before the value is bound; the input travels as data and is never parsed as SQL, so it is treated as a literal value.
4. Escaping tries to anticipate every bypass (encodings, comments, DB-specific syntax) and one miss reopens the hole; parameterisation removes the whole class by construction, wherever it is used.
5. No — parameters bind values, not identifiers like column names; validate the chosen column against an allow-list of permitted column names and use only that.

## Your variation

Explain why hand-written input filtering/escaping is a poor defence against SQL injection compared to parameterisation — giving one concrete bypass that beats a naive filter, and one legitimate input that a naive filter would wrongly reject.

## Workplace note

Fixing SQL injection properly with parameterised queries is fundamental secure-coding knowledge and among the first things a code reviewer checks. It is one of the oldest and still most damaging vulnerabilities, and knowing the correct, permanent defence — and being able to explain *why* it is permanent — protects every database-backed app you build and every team you join.
