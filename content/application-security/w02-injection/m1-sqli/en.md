---
id: m1-sqli
lang: en
title: "SQL injection: understand it to defend it"
minutes: 150
outcomes:
  - "Explain how SQL injection works."
  - "Identify vulnerable code."
  - "Fix it with parameterised queries."
kit: "lil-application-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Defend against the classic vulnerability

SQL injection has been breaching databases for decades and still does. Understand how it happens — by building the vulnerable pattern in your practice app and seeing why it fails — then fix it properly with parameterised queries, the correct, permanent defence.

## Concept

**SQL injection** happens when user input is concatenated into a SQL query, so input like a crafted string changes the query's meaning — letting an attacker read or alter data they shouldn't. The root cause is mixing *data* (user input) with *code* (the query). The fix is not to filter or escape by hand (fragile and error-prone) but to **separate data from code** with **parameterised queries / prepared statements**: the query structure is fixed, and input is passed as data that can never become code. You learn the vulnerable pattern (on your practice app) to understand it, then apply the correct fix — understanding *why* it's the right fix, not just copying it.

## Watch it done

Hawa shows the vulnerable pattern in the practice app — input concatenated into a query — and why a crafted input breaks it. Then she rewrites it with a parameterised query: the input can no longer change the query's meaning, by construction. 'Don't filter, separate,' she says. 'Data stays data. Parameterised queries make injection impossible, not just unlikely.'

## Lab

1. In your practice app, identify the SQL-injection-vulnerable pattern (input concatenated into a query).
2. Explain why it's exploitable (data becoming code).
3. Fix it with parameterised queries / prepared statements.
4. Verify the fix and commit it with an explanation of why parameterisation is the correct defence.

## Your variation

Explain why hand-written input filtering/escaping is a poor defence against SQLi compared to parameterisation.

## Workplace note

Fixing SQL injection properly with parameterised queries is fundamental secure-coding knowledge. It's one of the oldest and still most damaging vulnerabilities, and knowing the correct, permanent defence protects every database-backed app you build.
