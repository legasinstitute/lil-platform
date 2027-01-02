---
id: m3-surface-project
lang: en
title: "Project: a security assessment of a practice app"
minutes: 150
outcomes:
  - "Assess a deliberately-vulnerable app against the OWASP Top 10."
  - "Identify and prioritise weaknesses by severity (impact × likelihood)."
  - "Report findings defensively, each with impact and a concrete remediation."
  - "Produce a triage: if we fix only three things, fix these."
kit: "lil-application-security@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Hawa Jalloh
**Subject:** Assess an app like a defender

Assess a deliberately-vulnerable practice app — one built for learning, which you control — against the OWASP Top 10. Identify its weaknesses, rate them by severity, and report them the way a security engineer reports findings to the team that must fix them: clearly, with impact and remediation. This is your Week 1 proof, and it is the format you will use for real in every job after.

## Before you begin

You need a safe, legal target: an **intentionally-vulnerable** practice app such as OWASP Juice Shop, run locally on a machine you control. These apps exist for exactly this purpose. You will never run an assessment against an app you do not own or have written authorisation to test.

```console
$ docker run --rm -p 3000:3000 bkimminich/juice-shop   # a learning-vulnerable app, local only
$ # now browse http://localhost:3000 and assess it against the Top 10
```

The one idea to hold: **the point of finding a weakness is to fix it, so a finding is only finished when it carries a clear remediation.** This mission brings together Mission 1 (trust boundaries) and Mission 1b (the Top 10): you walk a vulnerable app, identify issues by category, rate each by **severity = impact × likelihood**, and write each as a *finding* a developer can act on — what it is, why it matters, how to fix it. Then you triage: if the team can only fix three things this sprint, which three? That triage, grounded in severity, is the most valuable sentence in the whole report.

## Concept

This is defensive assessment on a safe target. The method is the same one a professional uses on a real (authorised) app.

### The four steps

1. **Walk the app against the Top 10.** For each category, ask "is this present here?" — try the order-lookup with a changed id (A01), the login with a `'` in the field (A03), look at how errors are shown (A05), check the libraries (A06).
2. **Identify** each weakness precisely: where it is, how you triggered it, what it exposes.
3. **Rate** each by severity. A simple, defensible scale:

| Severity | Meaning (impact × likelihood) |
|---|---|
| Critical | full compromise or mass data exposure, easy to exploit |
| High | serious data/access impact, readily exploitable |
| Medium | limited impact or needs conditions |
| Low | minor, hard to exploit, or low-value |

4. **Report** each as a finding a team can act on.

### The finding format

A good finding is not "the app has XSS." It is structured so a developer can fix it without asking you questions:

```text
Finding AS-03 — Stored XSS in profile name           Severity: High (A03 Injection)
Where:   POST /profile, "name" field; rendered unescaped on /profile and /admin/users
Evidence: set name to <script>alert(document.cookie)</script>; it executes on view
Impact:  any user (incl. admins) viewing the profile runs attacker JS -> session theft
Fix:     HTML-encode the name on output (template auto-escaping); validate on input as defence-in-depth
```

Weakness, where, evidence, impact, fix — every time. A finding without a remediation is half a job.

### Triage

Teams have finite time. End the report with the triage a lead actually needs:

```text
If we fix only three things this sprint:
1. AS-01 Broken access control on /api/orders (Critical) — customers read each other's data
2. AS-04 Unsalted-MD5 password storage (Critical) — one DB leak = every account
3. AS-03 Stored XSS in profile name (High) — session theft, incl. admins
```

## Watch it done

Hawa runs a learning-vulnerable app locally and assesses it methodically. She changes an order id in the URL and reads someone else's invoice — broken access control, Critical. She inspects the database and finds unsalted MD5 password hashes — cryptographic failure, Critical. She sets her profile name to a `<script>` tag and watches it execute when the page renders — stored XSS, High. For each she writes the five-line finding — where, evidence, impact, fix — rates it, and at the end writes the triage. "We find them to fix them," she says. "A finding without a clear remediation is half a job; the triage is how we help the team spend its next sprint on the three things that matter most."

## Lab: Week 1 proof

1. Set up a deliberately-vulnerable practice app you control (e.g. Juice Shop, run locally).
2. Assess it against the **OWASP Top 10**; identify at least six weaknesses spanning at least four categories.
3. **Rate each** by severity (impact × likelihood) and write it as a **finding** (weakness, where, evidence, impact, remediation).
4. End with a **top-three triage**.
5. **Commit `assessment-report.md`** — the findings, ratings, remediations and triage. This is portfolio piece #3.

**Try it yourself:** for your highest-severity finding, write the remediation two ways — the quick mitigation a team could ship today (e.g. a WAF rule, disabling a feature) and the real fix (e.g. parameterized queries, server-side authorization). Note which you would recommend and why. Distinguishing a stop-gap from a real fix is a judgement a security engineer is paid for.

## Common mistakes

- A finding with no fix. "The app is vulnerable to X" helps no one; every finding must say how to remediate it, specifically enough to act on.
- Severity by gut. Rate by impact × likelihood and say why; a consistent scale lets the team trust your prioritisation and compare findings.
- Burying the lead. Developers and leads read the triage first; if "fix these three" is not there, the report fails its most important reader.
- Assessing a target you do not own. Only intentionally-vulnerable practice apps or apps you are authorised to test — anything else is illegal, whatever your intent.
- Listing only what a scanner found. Automated scanners miss access-control and logic flaws entirely; the access-control finding you get by *changing an id in the URL* is usually the most important one in the report.

## Go deeper

Professional severity rating often uses **CVSS** (the Common Vulnerability Scoring System), which produces a 0–10 score from factors like attack vector, complexity, privileges required, and impact to confidentiality/integrity/availability. You do not need the full calculator for an internal assessment — impact × likelihood is enough to triage — but knowing CVSS exists, and that a "9.8 critical" you see in a CVE advisory was computed that way, connects your reports to the wider vulnerability-management world you will meet in Week 7 (dependencies) and in GRC.

The hardest findings to get are the ones no tool reports: **business-logic** and **access-control** flaws. A scanner can flag a missing security header; only a human who understands what the app is *for* can notice that changing `id=1041` to `id=1042` returns another customer's order. That is why the manual, mindset-driven walk from Mission 1 matters — it finds the class of bug (A01) that tops the Top 10 precisely because tools cannot find it.

**Think it through:** your scan reports fifteen "findings", all missing HTTP security headers, all Low. You also found, by hand, one order endpoint that returns any customer's data. How should the report open? *(With the access-control finding as Critical, front and centre, and the fifteen header issues grouped into a single Low-severity "security headers" item. A report that lists sixteen findings as a flat list lets the one that matters drown in the fifteen that do not; severity and grouping are what make it actionable. The triage should read "fix the access-control flaw first" — the hand-found logic bug outweighs a page of scanner noise.)*

## Check yourself

1. Why is remediation the point of finding a weakness?
2. How do you rate a finding's severity?
3. What are the parts of a good finding?
4. Why include a top-three triage?
5. Why can an automated scanner not replace the manual assessment?

**Answers.**
1. Security exists to fix weaknesses before attackers exploit them; a finding with no clear fix does not help the team improve the software — it is half a job.
2. By impact × likelihood — how damaging it would be and how easily exploited — on a consistent scale, so the most dangerous issues are fixed first.
3. A clear statement of the weakness, where it is, the evidence/how it was triggered, the impact, and a concrete remediation the developers can act on.
4. Because teams have finite time; the triage tells the lead which few fixes buy the most risk reduction this sprint, which is the report's most useful output.
5. Because scanners miss access-control and business-logic flaws — the category that tops the Top 10 — since only a human who understands the app's purpose can spot that one user can reach another's data.

## Your variation

Add a one-line "if we fix only three things, fix these" summary to your report — the triage a team needs most — and make sure each of the three names its severity and the one-sentence reason it beat everything else.

## Workplace note

Assessing an app against the Top 10 and reporting findings with clear remediation and a triage is core defensive security work, and the report format here — weakness, where, evidence, impact, fix, then triage — is exactly what a dev team can act on and what a hiring manager wants to see you produce. It is how security engineers help teams find and fix weaknesses before attackers do, which is the whole purpose of the discipline.
