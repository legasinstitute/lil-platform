---
id: m3-roe-project
lang: en
title: "Project: scope and rules of engagement for a lab engagement"
minutes: 150
outcomes:
  - "Define scope and rules of engagement."
  - "Make a test authorized and safe."
  - "Document the engagement agreement."
kit: "lil-offensive-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Mustapha Sesay, Offensive Security Lead
**Subject:** Turn the rules into a real engagement agreement

You know the rule (authorization, W1.1) and the ethics (W1.2). This project makes them concrete: you will produce the actual documents that authorise and govern a real lab engagement — the scope, the rules of engagement, and the signed authorization — so that an engagement is provably authorized, safe for the target, and clear to everyone involved before a single packet is sent.

This is the paperwork that every professional engagement begins with, and producing a complete, unambiguous engagement agreement is a skill in itself — arguably the first one a junior tester must master, because no one will let you near a real system until they trust you to get this right. It is portfolio piece #1 for the course: the agreement that makes everything afterward legitimate. Keep it — you will reuse and refine this exact structure for every engagement you run, and a reviewer who sees you produce a clean one knows you understand the profession's non-negotiable starting point.

## Before you begin

You need no tools — this is a documentation and judgement project. Have W1.1 (authorization, scope, ROE) and W1.2 (ethics, sensitive-finding handling) fresh, because the agreement you produce operationalises both. You will write for a specific engagement: use the course practice lab as the target, or a realistic scenario of your own (a small web app and its server in an isolated lab network).

Approach it as real work, not a writing exercise. The agreement you produce here is the template you will adapt for every engagement you ever run, and getting into the habit now — of naming systems exactly, deciding every rule explicitly, and writing down what happens in the worst moments before they arrive — is what will make you someone a client can trust with real access later. A tester who can hand over a clean, complete, unambiguous agreement signals, before any technical work, that they are professional and safe; a tester whose scoping is vague signals the opposite, and experienced clients notice. This document is, quite literally, your first impression in the field.

Write as though a real client and a real tester will both sign and rely on this — because in practice, one day, they will. Ambiguity here is not a style problem; it is how engagements go wrong — a tester touches something the client thought was excluded, or the client expects a test the tester thought was forbidden. The agreement's job is to remove every such gap before testing starts.

## Concept

An engagement agreement is the set of documents that makes a test authorized, bounded, and safe. It has four parts, each built from the first two lessons:

**Authorization.** The signed statement, from someone with authority over the target systems, permitting the named testing in the named window. Without this, nothing else matters — it is the legal basis for the whole engagement.

**Scope.** The explicit in/out lists: every system that may be tested, and a clear statement that everything else is excluded. Precise enough that in the heat of testing there is never a judgement call about whether something is allowed.

**Rules of engagement.** How testing may proceed within scope: timing, allowed and forbidden techniques, data handling (straight from the ethics lesson), the emergency contact and escalation path, and what happens on a sensitive finding.

**Reporting and handling.** How findings will be delivered, to whom, how sensitive findings and any existing-breach discovery are handled, and confidentiality terms for everything the tester sees.

The agreement's single purpose is to eliminate ambiguity *before* testing, so that during testing every question already has an answer on paper. A good agreement is one that a tester under pressure, or a client reading an alarming alert, can consult and find the situation already addressed. The test of a clause is concrete: could two reasonable people read it and act differently? If so, it is not specific enough.

Seeing a weak clause rewritten into a strong one makes the standard tangible:

```text
weak clause -> strong clause
"test the web app and be thorough"
  -> "test app.lab.local and api.lab.local (and only these); attempt the OWASP
      Top 10 classes; demonstrate impact with minimal data access"
"let us know if anything's seriously wrong"
  -> "report critical findings to <contact> by phone within 1 hour of discovery;
      all findings in the written report within 5 working days"
"don't cause problems"
  -> "no denial-of-service; no data modification or exfiltration; testing against
      staging only; production is OUT of scope"
```

| Agreement part     | Answers, before testing starts                      | From  |
|--------------------|-----------------------------------------------------|-------|
| Authorization      | Are we permitted at all, and by whom?               | W1.1  |
| Scope              | Exactly what may and may not be touched?            | W1.1  |
| Rules of engagement| How, when, and within what limits?                  | W1.1  |
| Ethics/data terms  | What happens with sensitive data or a live breach?  | W1.2  |
| Reporting          | How are findings delivered and kept confidential?   | W1.2  |

| Ambiguity risk (bad)        | Specific version (good)                          |
|-----------------------------|--------------------------------------------------|
| "our web systems"           | "app.lab.local, api.lab.local; 10.10.5.0/24"     |
| "sometime next week"        | "Mon–Fri 09:00–17:00, 3–7 March"                 |
| "don't break anything"      | "no DoS; no data modification; staging only"     |
| "tell us what you find"     | "PDF report to <name> within 5 working days"     |
| "be careful with data"      | "note location only; never copy PII; report at once" |

In professional practice these parts are often split across named documents; knowing the names helps you recognise them in the field:

```text
the documents, by their professional names
- Statement of Work (SOW) .... what will be done, when, deliverables, cost
- Rules of Engagement (ROE) .. how testing proceeds, limits, contacts
- Authorization letter ....... the signed permission ("get out of jail")
- NDA / confidentiality ...... how what the tester sees is protected
(names and packaging vary; the SUBSTANCE — who/what/how/what-happens — does not)
```

## Watch it done

Mustapha assembles the engagement agreement for a lab test, drawing each part from the earlier lessons. He starts with the **authorization statement** — the thing that must exist before anything else:

```text
AUTHORIZATION
I, <owner name, title>, having authority over the systems listed in Scope,
authorise <tester name> to conduct security testing of those systems during
the window and under the rules below. This authorisation is valid 3–7 March 2027.
Signed: ____________________  Date: __________
```

Then **scope**, explicit and unambiguous — he deliberately includes a tempting exclusion to leave no doubt:

```text
SCOPE
IN  (may be tested):
    - 10.10.5.0/24
    - app.lab.local, api.lab.local
OUT (must NOT be tested):
    - everything not listed above, specifically including:
    - 10.10.6.0/24 (adjacent lab range — NOT authorised)
    - lab management/jump hosts
    - any internet-facing or third-party system
Rule: anything not explicitly IN is OUT. A lead pointing OUT = stop and ask in writing.
```

Next the **rules of engagement**, operationalising timing, technique limits, and the ethics lesson's data handling:

```text
RULES OF ENGAGEMENT
Timing:     Mon–Fri 09:00–17:00 only; notify contact before each session.
Allowed:    recon, port/vuln scanning, manual web testing, exploitation of
            IN-scope hosts to demonstrate impact.
Forbidden:  denial-of-service; social engineering of staff/users; any testing
            of OUT systems; modifying, deleting, or exfiltrating real data.
Data:       if real personal data is found — record location only, do NOT copy,
            report immediately. Minimise access to what proves a finding.
Sensitive:  evidence of an existing breach -> stop, preserve, CALL contact at once.
Contact:    <name>, <phone> — reachable during all testing windows.
```

Then **reporting and confidentiality**, so the end of the engagement is as clear as the start:

```text
REPORTING & CONFIDENTIALITY
- Findings delivered as a written report to <name> within 5 working days of the
  window closing; critical findings reported immediately, out of band.
- All information observed on the client's systems is confidential to this
  engagement and not retained after the report is delivered and accepted.
```

He runs a final **ambiguity check** over the whole document before anyone signs:

```text
ambiguity check
[ ] every in-scope system named exactly (no "etc", no "our systems")
[ ] out-of-scope stated explicitly, including the tempting adjacent range
[ ] window has specific dates AND hours
[ ] every technique is clearly allowed or forbidden (DoS? phishing? prod?)
[ ] data-handling and existing-breach steps are written down
[ ] reporting method, recipient, and timeline specified
[ ] signed by someone with authority over the systems
-> could two reasonable people read any clause and act differently? fix it if so.
```

He adds an **escalation-path annex**, so the highest-stakes moments have a rehearsed answer, not an improvised one:

```text
ESCALATION PATH
- testing breaks an in-scope system  -> stop that activity; call <contact> within 15 min
- critical, live-dangerous flaw       -> call <contact> immediately; written note same day
- evidence of an EXISTING breach      -> stop area; preserve; call <contact> NOW; do not
                                         continue until client directs
- contact unreachable                 -> <secondary contact>; if both unreachable, pause
                                         testing until reachable
```

He holds a short **kickoff confirmation** with the client so both sides start aligned:

```text
KICKOFF CONFIRMATION (before first packet)
[ ] client confirms scope IN/OUT is correct and current
[ ] client confirms the window and that staff are aware testing may trigger alerts
[ ] both sides confirm the emergency contact and escalation path
[ ] client confirms who receives the report and how
[ ] authorization is signed and in the tester's hands
-> confirmed by: <tester> and <client>, date ______
```

And he states the **confidentiality** terms plainly, because what a tester sees is often a client's most sensitive material:

```text
CONFIDENTIALITY
- everything observed on the client's systems is confidential to this engagement
- no client data is retained after the report is delivered and accepted
- findings are shared only with the named recipient(s) unless the client agrees otherwise
- the tester will not disclose the engagement's existence or results publicly without
  the client's written consent
```

"Now there is nothing to argue about mid-test," he says. "Every 'can I?' already has a written answer, the client knows exactly what will happen to their systems and their data, and I am provably authorized. That is what an engagement agreement is for — it turns the rules and the ethics into a document both sides can trust, before any risk is taken."

## Lab

You will produce a complete engagement agreement for a lab test.

1. **Write the authorization.** Draft the signed authorization statement: who authorises (with authority over the systems), what is permitted, the validity window, signature and date.
2. **Define scope precisely.** Produce the IN and OUT lists with specific IPs/domains/apps. Include at least one tempting out-of-scope item and mark it explicitly OUT, with the "not listed = out" rule stated.
3. **Write the rules of engagement.** Cover timing (dates and hours), allowed techniques, forbidden actions, data handling, sensitive-finding/existing-breach steps, and the emergency contact.
4. **Write reporting and confidentiality terms.** How findings are delivered, to whom, by when, how critical findings are escalated, and confidentiality of what is observed.
5. **Run the ambiguity check.** Apply the checklist; fix any clause that two reasonable people could read differently. Commit the complete agreement. In your note, point to the one clause you think most prevents a problem, and explain the problem it prevents.

**Try it yourself:** before writing the full agreement, take one vague clause — "test our web systems, don't break anything" — and rewrite it into specific, unambiguous scope and rules. That single rewrite is the whole skill of this project in miniature.

## Common mistakes

- **Vague scope.** "Our systems", "the web stuff", "etc." — each is an invitation to a boundary dispute or an unauthorized-access incident. Name everything specifically.
- **No out-of-scope list.** Stating only what is in leaves the tempting adjacent things ambiguous. Explicitly list key exclusions and the "not listed = out" rule.
- **Fuzzy timing.** "Next week" or "off-hours" is not a window. Give dates and hours, and a notification step.
- **Unspecified techniques.** If the agreement does not say whether DoS, phishing, or production testing is allowed, someone will assume wrongly. Decide each explicitly.
- **No data or breach handling.** The agreement must say what happens to real data found and what happens on an existing-breach discovery — these are the highest-stakes moments and must not be improvised.
- **Authorization from the wrong person.** A signature from someone without authority over the systems is not authorization. Confirm the signer can actually grant what they are granting.

## Go deeper

In professional practice this bundle of documents appears under names like the **statement of work (SOW)**, the **rules of engagement**, and the **authorization letter**, sometimes wrapped in a master services agreement and an NDA. The names and the legal packaging vary, but the substance is exactly what you built here: who permitted it, what is in and out, how it may be done, and what happens to what is found. Learning to produce this substance clearly is more valuable than memorising any particular template, because the template changes between firms and clients while the underlying questions never do.

A subtlety worth appreciating is that the agreement protects *both* parties, and a good tester frames it that way rather than as the tester covering themselves. The client gets certainty that their production systems will not be knocked over, their data will not be exfiltrated, and a live incident will be escalated immediately; the tester gets a clear boundary, a legal basis, and a pre-agreed answer to every "can I?". When both sides understand the agreement as mutual protection, scoping conversations go better — the client stops seeing caution as the tester being difficult and starts seeing it as professionalism. The documents are, in a real sense, the first deliverable of the engagement.

Finally, the habit this project builds — removing ambiguity *before* acting — generalises far beyond offensive security. Any work that touches someone else's systems, data, or risk benefits from the same discipline: agree precisely what is permitted, what is excluded, how it will be done, and what happens when something unexpected turns up, all in writing, before you start. In offensive security the stakes make it non-negotiable, which is why the course teaches it first; but an engineer who carries the "eliminate ambiguity before acting" habit into any high-stakes work is more trusted everywhere they go.

A complete agreement ends with an unambiguous **sign-off block**, because an agreement nobody signed is not an agreement:

```text
SIGN-OFF
Client (authority over the systems):  __________________  name/title  date ______
Tester (accepting the ROE):           __________________  name        date ______
This agreement is effective only when both signatures and all dates are present,
and testing begins no earlier than the start date above.
```

One more discipline makes the agreement trustworthy over a multi-day engagement: a short **daily pre-flight**, because an agreement signed on Monday still governs Thursday, and drift is gradual:

```text
daily pre-flight (each testing day)
[ ] today falls inside the signed window
[ ] my targets for today are all IN scope
[ ] the emergency contact is reachable now
[ ] nothing in yesterday's testing changed the scope without it being written down
-> the agreement is a living checklist, re-read daily, not a document filed once
```

Writing an engagement agreement well is, underneath, a lesson in thinking clearly about risk and permission — skills that outlast any tool or technique. The specific documents will change across firms and decades, but the discipline of deciding, precisely and in writing, what is permitted and what happens when the unexpected occurs is the same discipline that governs every serious piece of work that touches someone else's systems or data. That is why this is the course's first project: it is not paperwork for its own sake, it is the habit of mind that makes everything afterward safe to do.

A common beginner worry is that all this documentation slows down the "real" work, or makes the tester look timid. The opposite is true, and it is worth understanding why. A clear agreement actually lets the engagement move *faster*, because nobody has to stop and negotiate mid-test when a question arises — the answer is already written. It also makes the tester look more competent, not less: clients who have been through engagements before associate precise scoping with experienced professionals and vague, eager "I'll just test everything" energy with people who will get them (or themselves) into trouble. The agreement is where you demonstrate judgement before you have demonstrated a single technical skill, and judgement is what the client is really buying.

There is also a quieter benefit: the act of writing the agreement forces you to understand the engagement properly. To scope precisely you must learn what systems exist and who owns them; to write the rules you must think through what could go wrong and how you would respond; to specify reporting you must know who will act on your findings. By the time a thorough agreement is written, you understand the engagement far better than you would have by diving straight into testing — and that understanding makes the testing itself sharper and safer. The document is not a tax on the work; it is the first and often most clarifying part of the work, and treating it that way is a habit that will distinguish you throughout your career.

## Check yourself

1. What is the single purpose of an engagement agreement? **Answer:** To eliminate ambiguity before testing starts, so that during the test every question ("can I touch this? do this? keep this?") already has a written answer both sides agreed to.
2. What are the four parts of the agreement? **Answer:** Authorization (who permits it), scope (what is in/out), rules of engagement (how/when/limits, including data and breach handling), and reporting/confidentiality (how findings are delivered and kept).
3. Why include an explicit out-of-scope list, not just an in-scope one? **Answer:** To remove ambiguity about tempting adjacent systems; stating "not listed = out" plus naming key exclusions leaves no judgement call mid-test.
4. What is the test of whether a clause is specific enough? **Answer:** Could two reasonable people read it and act differently? If so, it is ambiguous and must be tightened.
5. Who must sign the authorization, and why does it matter? **Answer:** Someone with actual authority over the systems being tested; a signature from someone who cannot grant that permission is not valid authorization and leaves the testing unauthorized.

## Your variation

Add a short "escalation path" annex to your agreement: a step-by-step of exactly who the tester contacts, how, and how fast, for each of — a system broken by testing, a critical live-dangerous flaw, and evidence of an existing breach. Commit it with the agreement.

## Workplace note

Producing a clear, complete engagement agreement is the first professional skill an offensive-security practitioner must demonstrate, because it is the thing that makes everything else permissible. It turns the rule (authorization) and the ethics into a document that both the client and the tester can rely on, removing the ambiguity that is how engagements go wrong. An engineer who can scope precisely, write unambiguous rules of engagement, specify data and breach handling, and confirm valid authorization is someone a client can safely engage — and the agreement they produce is the foundation on which every technique in the rest of this course is legally and ethically allowed to stand. Build it carefully now, and you carry a reusable template — and the judgement behind it — into every engagement that follows.
