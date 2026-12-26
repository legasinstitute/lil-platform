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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Test for vulnerabilities automatically

You can't manually review every line for security. Learn automated security testing — static analysis (SAST) of your code and dynamic analysis (DAST) of your running app — and, crucially, how to triage the findings (real issues vs false positives), on a practice app.

## Concept

Automated security testing scales vulnerability finding. **SAST** (static application security testing) analyses your **source code** for vulnerable patterns (injection, hardcoded secrets, unsafe APIs) without running it. **DAST** (dynamic) tests the **running app** from the outside, like an attacker probing it (e.g. OWASP ZAP), finding issues that only appear at runtime. Both are essential and complementary, but both produce **false positives**, so the real skill is **triage**: reading findings, confirming which are real, prioritising by severity, and dismissing noise with reasoning. You run SAST and DAST on a practice app and triage the results — understanding what each tool can and can't catch.

## Watch it done

Hawa runs a SAST scan (flagging code-level issues) and a DAST scan with ZAP (probing the running app). She triages: some findings are real and serious, some are false positives she can explain and dismiss. 'The tools find candidates, you confirm which are real,' she says. 'SAST reads the code, DAST attacks the running app — you need both, and you need the judgement to tell signal from noise.'

## Lab

1. Run SAST on a practice app's code; run DAST (e.g. OWASP ZAP) against the running app.
2. Triage the findings: confirm real issues, dismiss false positives with reasoning, prioritise by severity.
3. Explain what SAST and DAST each can and can't catch.
4. Commit a triaged findings report.

## Your variation

Find one issue SAST caught that DAST missed (or vice versa) and explain why — showing why you need both.

## Workplace note

Automated security testing with triage is how security scales to real codebases. Knowing how to run SAST and DAST and, critically, tell real findings from noise, is a core, directly-employable application-security skill.
