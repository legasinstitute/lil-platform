---
id: m1-security-testing-basics
lang: en
title: "Security testing basics"
minutes: 180
outcomes:
  - "Test for the common web vulnerability classes."
  - "Run a safe dynamic scan of a web app."
  - "Report security findings responsibly."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Test the portal for the obvious holes

QA must catch the common security holes before attackers do. Test the KFL portal (our own test build only) for the OWASP Top 10 basics — injection, XSS, broken access control, missing auth — by hand and with a safe automated scan, and report what you find responsibly. You only ever test systems you are authorised to test.

## Concept

Security testing is QA aimed at the **OWASP Top 10** classes. The ones a tester checks first:

- **Injection** (SQL/command): does a crafted input (`' OR '1'='1`) change behaviour? (The fix — parameterised queries — is Web Dev week 8; your job is to find it.)
- **XSS**: does user text (`<img src=x onerror=alert(1)>`) execute in another user's page?
- **Broken access control**: can one user reach another's data (the API authorization tests from week 4, extended)?
- **Authentication**: are there endpoints with no auth that should have it? Weak lockout?
- **Security misconfiguration / exposure**: stack traces, secrets, verbose errors, missing security headers.

**Automated help**: **OWASP ZAP** can run a **baseline/passive scan** that spiders the app and flags issues without attacking — safe to run against your test build. Treat its output as **leads to verify**, not gospel (scanners have false positives).

**Rules of engagement**: test **only** systems you are explicitly authorised to test (here, the practice portal in your own environment). Never scan or attack a site you do not own. Report findings privately and responsibly, with clear repro and impact.

## Watch it done

Patrick runs a ZAP baseline scan on his local portal build: it flags missing security headers and a reflected parameter. He verifies the reflected one is real XSS by hand, confirms the missing-header findings, and discards one false positive. He also re-runs his access-control checks. Each real finding gets a report: what, how to reproduce, impact, OWASP class — shared responsibly.

## Lab

1. On your **own** portal test build only, test for the basics: injection, XSS, broken access control, missing auth — by hand with crafted inputs.
2. Run an OWASP ZAP **baseline/passive** scan; verify its findings by hand (discard false positives).
3. Write `SECURITY-FINDINGS.md`: each real finding with repro, impact and OWASP class; note the rules of engagement you followed. Commit.

## Your variation

For one finding, write an automated regression test (API or UI) that fails while the vulnerability exists and will pass once it is fixed — turning a security bug into a guarded test.

## Workplace note

A tester who can run a safe scan, verify the real findings, and report them responsibly catches the common, costly vulnerabilities before release — and knows the one rule that matters: only test what you are authorised to test. That judgement is as important as the technique.
