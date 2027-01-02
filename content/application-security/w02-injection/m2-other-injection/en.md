---
id: m2-other-injection
lang: en
title: "Command, template and other injection; input validation"
minutes: 150
outcomes:
  - "Recognise command, template and other injection as one family with one root cause."
  - "Apply the separate-data-from-code principle with safe APIs across contexts."
  - "Use allow-list input validation as defence in depth, not as the primary fix."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Generalise the injection defence

Injection is not only SQL. Learn the other important injection types — command injection, template injection — and the one principle that defends them all, plus input validation as a defence-in-depth layer. Fix real examples in your practice app, and show that you are applying a principle, not memorising cases.

## Before you begin

You work in your practice app. The command-injection examples use Python's `subprocess`; the same argument-array idea exists in every language (`exec` argument lists, not shell strings).

```console
$ python3
>>> import subprocess
>>> host = "8.8.8.8; rm -rf /tmp/demo"      # attacker-controlled "host"
```

The one idea to hold: **every injection is the same bug — untrusted data reaching an interpreter as code — so one principle defends the whole family: never pass untrusted input into an interpreter as code; use an API that keeps data and code apart.** SQL injection (Mission 1) is the database case; command injection is the shell case; template injection is the template-engine case; there are LDAP, XPath and others. The defence is always structural: parameterise (SQL), pass arguments as an array with no shell (commands), use the template engine's data context (templates). On top of that, **allow-list input validation** — define what valid input looks like and reject everything else — is a valuable *second* layer that narrows what reaches your code, but it is never the primary fix.

## Concept

Injection is a family with one root cause — **data becoming code** — in different interpreters.

| Type | Input reaches… | Safe API (separate data from code) |
|---|---|---|
| SQL injection | the database query parser | parameterised queries |
| Command injection | a shell | pass an argument array, no shell |
| Template injection | a template engine | render data through the engine's data context, never `eval` user templates |
| LDAP / XPath injection | a directory / XML query | the library's parameter binding / escaping API |

### Command injection, concretely

The vulnerable pattern builds a shell string from input:

```python
import os
os.system("ping -c1 " + host)      # VULNERABLE: host = "8.8.8.8; rm -rf /" runs rm
```

The shell sees `;` as a command separator, so the attacker's `host` runs arbitrary commands. The fix is to **not use a shell at all** — pass the program and its arguments as a list, so the input is only ever one argument:

```python
import subprocess
subprocess.run(["ping", "-c1", host])   # SAFE: host is a single argument, not shell syntax
```

Now `host = "8.8.8.8; rm -rf /"` is passed to `ping` as one (invalid) hostname; the `;` is literal data, not a separator, so nothing else runs. This is the command-line echo of parameterisation: the structure (`ping -c1 <arg>`) is fixed, and input is bound as data.

### Input validation is the second layer

Allow-listing — "a hostname matches this pattern; reject anything else" — is worth adding:

```python
import re
if not re.fullmatch(r"[A-Za-z0-9.\-]{1,253}", host):
    raise ValueError("invalid host")
```

But note the order of importance: the safe API makes injection *impossible*; validation makes hostile input *rarer and smaller*. Validation alone is a filter (bypassable); the safe API alone is already safe; together they are defence in depth. Never ship validation *instead of* the safe API.

## Watch it done

Hawa shows a "network tools" page in the practice app that pings a host the user types, built with `os.system("ping " + host)`. She sets `host` to `8.8.8.8; id` and the page prints the output of `id` — command injection. She fixes it by switching to `subprocess.run(["ping","-c1",host])`, and the same input now just fails as a bad hostname. Then she adds the allow-list regex on top. "Same principle as SQLi," she says. "Don't let data become code — use the safe API, and validate as a second layer. One idea defends the whole injection family; you will never have to memorise them case by case."

## Lab

1. **Identify** command/template injection (or similar) in your practice app — input reaching a shell, or a user-supplied template rendered as code.
2. **Fix it** with the safe API that separates data from code (argument array and no shell for commands; the engine's data context for templates).
3. **Add allow-list input validation** as defence in depth, and say explicitly that it is the second layer, not the fix.
4. **Verify** (the injection that worked now fails safely; normal use works) and commit, explaining the shared principle.

**Try it yourself:** take your command-injection fix and confirm it is the *API*, not the validation, doing the work: temporarily remove your allow-list regex but keep the argument-array call, and show the injection still fails. Then remove the argument-array fix but keep the regex, and find an input that still gets through. This proves which layer is the wall and which is the moat.

## Common mistakes

- Escaping shell metacharacters by hand. Like SQL escaping, it is a bypass treadmill; avoid the shell entirely with an argument array instead.
- Using `shell=True` (or the language's equivalent) with any input in the string. That re-introduces the shell parser and the whole vulnerability; pass a list and leave `shell` off.
- Shipping validation as the primary defence. An allow-list narrows input but can be bypassed and breaks on legitimate edge cases; it supplements the safe API, it does not replace it.
- `eval`-ing or rendering user-supplied templates/expressions. Server-side template injection often leads to remote code execution; never treat user input as a template or expression to execute.
- Thinking each injection type needs a different mental model. They are one bug in different interpreters; learn the principle once and apply the right safe API per context.

## Go deeper

Server-side template injection (SSTI) is worth a closer look because it is less famous and often more severe: many template engines can evaluate expressions, so if user input is rendered *as a template* (not as data passed to a template), an attacker can often reach the host language and achieve remote code execution. The fix is the same principle — pass user input as a *value* into a fixed template, never let user input *be* the template — and, where a feature genuinely needs user-authored templates, use a sandboxed, logic-less engine.

The "avoid the shell" rule generalises into a design preference worth carrying everywhere: prefer APIs that take structured arguments over APIs that take a string you have to build. A function that takes `(program, [args])` cannot be injected the way a function that takes `"program args…"` can; a query builder that binds parameters cannot be injected the way string concatenation can. When you get to choose an API, choose the one where data cannot become code.

**Think it through:** a teammate fixes command injection by carefully escaping the user's input before putting it in the `os.system` string, and tests several payloads that are now blocked. Why is the argument-array fix still better? *(Because escaping keeps the shell in the loop and remains a denylist of tricks — different shells, quoting, encodings and newlines give bypasses, and one missed case reopens remote code execution. The argument-array call removes the shell entirely, so there is nothing to escape and no metacharacters have meaning; it is structurally safe rather than safe-until-someone-finds-a-bypass. Fewer lines, no shell, no treadmill.)*

## Check yourself

1. What single root cause unites SQL, command and template injection?
2. Why does passing an argument array (no shell) prevent command injection?
3. Is input validation the primary fix for injection? What is it instead?
4. Why is `shell=True` with built-from-input strings dangerous?
5. What makes server-side template injection especially severe?

**Answers.**
1. Untrusted data reaching an interpreter as code (data becoming code) — the same bug in a database, a shell, or a template engine.
2. Because the program and its arguments are passed as separate list items with no shell to parse them, so metacharacters like `;` are literal data in one argument and cannot start new commands.
3. No — the primary fix is the safe API that separates data from code; validation (allow-listing) is a defence-in-depth second layer that narrows input but can be bypassed.
4. It invokes the shell to parse the built string, so any shell metacharacters in the input are interpreted, re-introducing command injection.
5. Because template engines can evaluate expressions, so input rendered as a template can often reach the host language and achieve remote code execution — among the most severe outcomes.

## Your variation

Explain why avoiding the shell entirely (calling programs with argument arrays) prevents command injection better than escaping — and give one concrete shell metacharacter or trick that a naive escaping filter tends to miss.

## Workplace note

Understanding that injection is one problem with one principle — separate data from code — lets you defend the whole family across any context, which is among the most transferable secure-coding ideas there is. In a code review you stop hunting for specific payloads and start asking one question everywhere input meets an interpreter: "is this input passed as data, or could it be parsed as code?"
