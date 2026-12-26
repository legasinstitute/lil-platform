---
id: m1-web-testing
lang: en
title: "Testing the web application layer"
minutes: 150
outcomes:
  - "Test a web app methodically."
  - "Find common web weaknesses."
  - "Map findings to the OWASP Top 10."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Test where most attacks land

Web applications are the most common attack target. Learn to test the web layer methodically against the vulnerable web app in your lab — finding the common weaknesses (the OWASP Top 10 classes) through structured testing — so you can assess a web app the way a professional tester does.

## Concept

Most real-world attacks target **web applications**, so web testing is central. You test the vulnerable web app in your **lab** methodically (following a structured guide like the **OWASP Web Security Testing Guide**), looking for the common weakness classes — the same ones defenders fix: injection, broken authentication and access control, cross-site scripting, misconfigurations, and more (the OWASP Top 10). The tools help (an intercepting proxy like Burp or ZAP to inspect and manipulate requests), but the skill is **methodical coverage** (test every function, every input, every trust boundary) and **recognising weaknesses** (knowing what each class looks like). You map findings to the Top 10 so they're understandable and tie directly to known remediation. This validates the defensive application-security knowledge from the attacker's side — on your own lab app.

## Watch it done

Mustapha tests the lab's vulnerable web app methodically with an intercepting proxy, working through the OWASP testing guide: he probes inputs, trust boundaries and auth, finding injection and access-control weaknesses, each mapped to the Top 10. 'Web is where most attacks land,' he says. 'Methodical coverage finds the weaknesses; mapping to the Top 10 ties each straight to a known fix. Same classes the defenders learn — from the other side.'

## Lab

1. Test the vulnerable web app in your lab methodically (every function, input, trust boundary).
2. Find common web weaknesses using an intercepting proxy and structured testing.
3. Map each finding to the OWASP Top 10.
4. Commit the web-testing findings.

## Your variation

For one finding, describe both the attacker's view (how it's exploited) and the defender's fix — showing the two sides meet.

## Workplace note

Methodical web application testing — finding the common weakness classes through structured coverage — is central to offensive security because web apps are the most common target. Mapping findings to the OWASP Top 10 ties attack directly to remediation, making the testing immediately useful to defenders.
