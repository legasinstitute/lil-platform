---
id: m4-common-attacks-and-defences
lang: en
title: "Common attacks and defences"
minutes: 180
outcomes:
  - "Explain common attacks: phishing, credential stuffing, malware and ransomware, injection, misconfiguration, supply chain."
  - "Demonstrate SQL injection on a practice app and fix it with parameters."
  - "Map attacks to defences and to the kill chain."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The customer lookup page

A student intern built a small internal "customer lookup" web page last year. Someone just told me that typing `' OR '1'='1` into its search box shows every customer. Learn the main attack types, prove the problem on the practice copy, fix it, and tell me what else we should worry about.

## Concept

**Common attacks, how they work, main defences**

| Attack | How | Main defences |
|---|---|---|
| Phishing / social engineering | Trick people into clicking, paying or giving credentials | Awareness, MFA/passkeys, email filtering, payment verification |
| Credential stuffing / brute force | Leaked or guessed passwords | MFA, unique passwords, rate limiting, lockout, breach monitoring |
| Malware / ransomware | Malicious code via attachments, downloads, exposed services | Patching, least privilege, EDR, allow-listing, offline backups |
| Injection (SQL, command) | User input treated as code | Parameterised queries, input validation, least-privileged DB accounts |
| Cross-site scripting (XSS) | User input shown as HTML/JS in other users' browsers | Output encoding, templating, Content Security Policy |
| Misconfiguration | Default passwords, open storage, exposed admin pages | Hardening baselines, configuration review, scanning |
| Supply chain | Compromised software, libraries or suppliers | Trusted sources, pinned versions, signatures, vendor review |
| Denial of service | Overwhelming a service | Rate limiting, CDNs, capacity, provider protection |

**SQL injection** happens when code builds a query by pasting user input:

```python
q = f"SELECT name, phone FROM customers WHERE name = '{name}'"     # VULNERABLE
```

Input `' OR '1'='1` makes the condition always true. The fix is **parameters**, which keep data as data:

```python
rows = con.execute("SELECT name, phone FROM customers WHERE name = ?", (name,)).fetchall()
```

**The kill chain** (reconnaissance → initial access → execution → persistence → privilege escalation → lateral movement → exfiltration or impact) shows that defence works best in layers (**defence in depth**): stop an attack at any step and it fails. MITRE ATT&CK catalogues real techniques by step.

**Ethics:** you test only systems you own or have written permission to test. The practice app runs only on your own computer (Week 10 covers the law).

**Visual:** the step-through "Kill chain at KFL" follows a phishing email to ransomware across seven steps and shows which control from this course would have stopped each one.

## Watch it done

Kwame runs the practice app (`lil-check vulnapp` serves it on `http://127.0.0.1:8766` only), types `Kamara` (one result), then `' OR '1'='1` (all 60 customers). He opens `vulnapp.py`, finds the f-string query, replaces it with a parameterised query, restarts, and shows the injection now returns nothing. He adds a test that fails on the old code and passes on the new.

## Lab

1. Run `lil-check seed cc-w09` (if not done) and `lil-check vulnapp`. Confirm the injection on your own machine.
2. Fix `CC/W09/vulnapp.py` with parameterised queries. Add input length validation. Add `test_vulnapp.py` that proves the injection no longer works.
3. Map the 10 incidents in `CC/W09/incidents.md` to attack type, kill-chain step reached, and the control that would have stopped it earliest.
4. Write a one-page note to Kwame: what you found, what you fixed, three other things to check in internal apps.
5. Run `lil-check cc-w09-m4`. It attacks your fixed app with a set of injection strings.

## Your variation

A colleague wants to "test" the courier's website for SQL injection because "it's for a good cause". Explain why he must not, and what the legitimate route is.

## Check

Answer the questions in this Mission's check.

## Workplace note

Injection and broken access control have topped the OWASP Top 10 web risks for years. Security Operations (LIL's flagship path) builds directly on this mission: detecting these attacks in logs, and responding when defences fail.
