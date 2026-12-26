---
id: m2-other-injection
lang: en
title: "Command, template and other injection; input validation"
minutes: 150
outcomes:
  - "Recognise other injection types."
  - "Apply the separate-data-from-code principle."
  - "Validate input as defence in depth."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Generalise the injection defence

Injection isn't only SQL. Learn the other important injection types (command injection, template injection) — and the one principle that defends them all — plus input validation as a defence-in-depth layer, fixing examples in your practice app.

## Concept

Injection is a family: **command injection** (user input reaching a shell command), **template injection**, LDAP injection, and more — all the same root cause (data becoming code) in different contexts. So the defence generalises: **never pass untrusted input into an interpreter as code**; use safe APIs that separate data from code (parameterised calls, avoiding shells, context-aware libraries). On top of that, **input validation** — allow-list what valid input looks like and reject the rest — is a valuable defence-in-depth layer (not the primary fix, but it narrows what reaches your code). You fix command/template injection examples using the right safe APIs, applying the one principle across contexts.

## Watch it done

Hawa shows command injection in the practice app (input reaching a shell) and fixes it by using a safe API that passes arguments as data, not building a shell string. She adds allow-list validation on top. 'Same principle as SQLi,' she says. 'Don't let data become code. Use the safe API, and validate as a second layer. One idea defends the whole injection family.'

## Lab

1. Identify command/template injection (or similar) in your practice app.
2. Fix it by using safe APIs that separate data from code (e.g. pass arguments, don't build shell strings).
3. Add allow-list input validation as defence in depth.
4. Verify and commit, explaining the shared principle.

## Your variation

Explain why avoiding the shell entirely (calling programs with argument arrays) prevents command injection better than escaping.

## Workplace note

Understanding that injection is one problem with one principle — separate data from code — lets you defend the whole family across any context. It's among the most transferable secure-coding ideas there is.
