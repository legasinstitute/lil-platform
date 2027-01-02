---
id: m1b-ethics-disclosure
lang: en
title: "Professional ethics and responsible disclosure"
minutes: 90
outcomes:
  - "Apply the ethics of offensive security."
  - "Explain responsible disclosure."
  - "Handle sensitive findings properly."
kit: "lil-offensive-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Mustapha Sesay, Offensive Security Lead
**Subject:** The rules nobody writes down — until you break one

Authorization (last lesson) keeps you on the right side of the law. Ethics keeps you on the right side of the profession — and the two are not the same. There are many things you are *legally allowed* to do on an authorized engagement that you still should not do: reading more of someone's private data than you need, sitting on a critical flaw, dumping a vulnerability publicly before the owner can fix it. Offensive security hands you real power over other people's systems and data, and the discipline that makes that power safe is professional ethics.

Your job here is to understand the ethics that govern the work, how **responsible disclosure** gives a vulnerability to the people who can fix it without handing it to attackers, and how to handle the sensitive things you will inevitably stumble across — real personal data, evidence of an existing breach, things you were never meant to see. These are the judgement calls that define whether you are trusted with this work.

## Before you begin

You need no tools — this lesson is about conduct and judgement. But treat it with the seriousness of a technical skill, because the ethical lapses that end offensive-security careers are rarely about breaking the law; they are about breaking trust: reading data you did not need to, disclosing carelessly, or mishandling something sensitive. Clients hire testers to *find* their weaknesses, which means trusting them with exactly the access an attacker would abuse. That trust is the profession's entire currency.

This lesson pairs with the last: authorization is the legal foundation, ethics is the professional one, and the project that follows ties both into a real engagement agreement.

## Concept

Professional ethics in offensive security come down to a handful of principles that all serve one goal: you are there to *help* the organisation become more secure, never to harm it, expose it, or take advantage of the access you were given.

**Minimise harm.** Your testing should disturb the target as little as possible while still demonstrating the risk. You prove a vulnerability is exploitable; you do not exploit it further than needed to show impact. You do not delete data, degrade service, or pivot for the thrill of it.

**Respect confidentiality and privacy.** You will see things — internal systems, business secrets, personal data. You access only what you need to demonstrate the finding, you do not copy or keep sensitive data, and everything you learn is confidential to the engagement. What you see on a client's systems stays with the client.

**Report honestly and completely.** You report what you actually found — no exaggerating severity to look impressive, no hiding a mistake you made, no quietly dropping a finding that is awkward. The client makes decisions based on your report; its honesty is a safety-critical property.

**Stay within scope and authorization.** The ethical duty reinforces the legal one: even when you *could* reach further, you do not. Restraint is part of the job.

**Do not weaponise or hoard.** A vulnerability you find belongs, in effect, to the people who must fix it — not to you to keep, sell, or use elsewhere.

A quick self-check you can run at any moment during an engagement:

```text
ethics self-check (ask mid-test)
- am I accessing more than I need to prove this finding?      -> stop, narrow
- am I about to keep a copy of real data?                      -> don't; note location
- would I be comfortable if the client watched this action?    -> if not, reconsider
- am I reaching beyond scope "because it's interesting"?        -> stop, ask in writing
- is my report going to be fully honest about this?            -> it must be
```

The line between legal and ethical is worth making explicit, because legal is only the floor:

```text
legal vs ethical (both required)
legal   : did I have authorization?            (the law's question)
ethical : given authorization, did I act well? (the profession's question)
examples of LEGAL-but-UNETHICAL:
  - dumping a whole user table when one row proved the flaw
  - keeping a copy of PII "for reference" after the engagement
  - inflating a finding's severity to look impressive
```

| Ethical principle        | In practice                                      |
|--------------------------|--------------------------------------------------|
| Minimise harm            | Demonstrate impact; don't exceed what proves it  |
| Confidentiality          | What you see on their systems stays with them    |
| Privacy                  | Access the least data needed; never keep it      |
| Honest reporting         | Report real findings and real severities         |
| Restraint / scope        | Don't reach further just because you can          |
| No hoarding/weaponising  | The flaw goes to those who must fix it            |

**Responsible disclosure** is the ethic applied to *sharing* a vulnerability. When you find a flaw — in an engagement, in a bug-bounty program, or by accident — the goal is to get it fixed without handing attackers a weapon in the meantime. The responsible path gives the vulnerability first to the party who can fix it, privately, with reasonable time to do so, and only then (if at all) goes public.

| Disclosure model          | What happens                                        | Trade-off                                 |
|---------------------------|-----------------------------------------------------|-------------------------------------------|
| Coordinated (responsible) | Tell the owner privately; agree a fix timeline; disclose after | Balances fixing vs public awareness  |
| Full disclosure           | Publish the details immediately, publicly           | Pressures a fix but arms attackers now    |
| Non-disclosure            | Never tell anyone                                   | Flaw stays exploitable; owner can't fix   |
| Bug bounty / VDP          | Report via the owner's published program            | Structured, sanctioned, often rewarded    |

Coordinated disclosure is the professional default: report privately, give a reasonable window to fix (often cited around 90 days, but agreed case by case), stay in contact, and coordinate any public write-up with the owner. On an engagement, disclosure is simply to your client, per the reporting terms you agreed.

The coordinated-disclosure timeline, in outline:

```text
coordinated disclosure timeline
day 0    : report privately to the owner (security contact / VDP / bug bounty)
day 0–N  : owner acknowledges, investigates, develops and ships a fix
~day 90  : (suggested default) fix available; agree timing of any public note
after fix: coordinated public write-up, if any — crediting as agreed
escalate : if the owner is unresponsive and users are at risk, consider a measured
           step-up — but full public drop is an ethical last resort, not a reflex
```

When an organisation publishes a **vulnerability disclosure policy (VDP)** or runs a **bug-bounty program**, use it — it is the sanctioned, legally-safest channel:

```text
if the target has a published VDP / bug-bounty program
- read its scope and rules FIRST (it defines what you may test and report)
- report through the stated channel, in the stated format
- staying within the policy is both the responsible and the legally-safe route
- outside an engagement, a VDP is often your only authorization to test at all
```

Finally, **handling sensitive findings**. Sometimes you find more than a vulnerability — real personal data, evidence the organisation has *already* been breached, or material that is illegal to possess. These require specific restraint:

| If you find…                         | Do                                                    |
|--------------------------------------|-------------------------------------------------------|
| Real personal/customer data          | Note its location only; do NOT copy it; report it     |
| Evidence of an existing breach       | Stop, preserve state, report to the client immediately|
| Illegal content (e.g. abuse material)| Stop, do not access further, follow law/contract, escalate at once |
| Something outside scope              | Do not touch; report that it exists                   |
| A critical, actively-dangerous flaw  | Report immediately, out of band — don't wait for the report |

## Watch it done

Mustapha is mid-engagement and hits three ethical moments in one afternoon. First, he demonstrates a SQL injection and has to decide how far to take it:

```text
minimise-harm decision
found:   SQL injection in the search endpoint
could:   dump the entire users table to "prove" it
do:      extract ONE non-sensitive row (e.g. a count, or a single test record)
         to demonstrate the flaw, screenshot it, and STOP.
why:     one record proves exploitability. Dumping the table would expose real
         people's data for no added value — harm with no benefit.
```

"I prove it works. I don't rummage. The finding is 'the users table is readable via injection' — I don't need to actually read everyone's data to say that." Then the injection reveals real customer records, and he handles the sensitive data correctly:

```text
sensitive-data handling
saw:     the query returns real names, emails, password hashes
do:      record that real PII is exposed and where; do NOT copy the data;
         note it in findings as high-severity; move on.
never:   save a copy "for the report", paste it into notes, or keep it after.
```

Later he finds something worse — signs the client was *already* compromised before his test began:

```text
existing-breach discovery
saw:     a web shell and outbound connections that predate my engagement
do:      STOP active testing in that area; preserve what I've observed; contact
         the client's emergency contact IMMEDIATELY, out of band.
why:     this is now possibly a live incident, not a test finding. The client
         needs to invoke incident response now, not read about it in my report
         next week. Continuing could also contaminate evidence.
```

"That one comes out of the normal flow entirely — I don't finish my test plan and mention it later. A live breach is an emergency phone call." Finally, after the engagement, a question of **disclosure** comes up — he found a flaw in a third-party library the client uses, not just in the client's own code:

```text
coordinated disclosure (third-party flaw)
found:   a vulnerability in an open-source library, discovered during the test
do:      report to the CLIENT in the engagement report; AND, with the client's
         agreement, report privately to the library's maintainers via their
         security contact, giving them reasonable time to fix before any public note.
never:   tweet the exploit, publish a PoC immediately, or sell/keep it.
```

He drafts the private disclosure note — factual, helpful, not a threat:

```text
to: security@<library project>
We found a vulnerability in <library> <version> during authorised testing:
<short, factual description + impact>. We are disclosing privately so you can
fix it. We propose coordinating public disclosure after a fix is available
(suggested ~90 days). Happy to help verify a fix. — <name>
```

He keeps a sensitive-finding decision tree pinned where he can see it, because these calls must be fast and right:

```text
sensitive-finding decision tree
found real PII ............... record location only, don't copy, report -> continue
found existing breach ........ STOP area, preserve, CALL contact now -> pause test
found illegal content ........ STOP, don't access further, escalate per law/contract now
found something out of scope . don't touch, note it exists, ask in writing
found critical live-danger ... report immediately out of band, don't wait for the report
```

And he writes the client-facing critical-finding note differently from the vendor one — urgent and direct:

```text
to: <client emergency contact>   (out of band, immediately)
Urgent: during testing I found <critical finding / evidence of existing breach>.
This needs attention now, ahead of my full report. Recommend <immediate step>.
Can we talk in the next few minutes? — <name>
```

"Ethics is doing the right thing with the access and the knowledge the job gives you, especially when no one is watching and the law would not stop you. Minimise harm, respect what you see, report honestly, disclose responsibly, and treat the genuinely sensitive things as emergencies. That is what makes a client able to trust a stranger with the keys."

## Lab

You will work through the ethics and disclosure decisions for realistic situations.

1. **Write your ethics standard.** In your own words, write the principles you will hold to (minimise harm, confidentiality, privacy, honest reporting, restraint, no hoarding), each with one concrete example of following it and one of breaking it.
2. **Handle sensitive findings.** For each of these, write what you would do and why: you find real customer PII; you find evidence of an existing breach; you find something outside scope; you find a critical flaw that is actively dangerous right now.
3. **Choose a disclosure path.** Given a vulnerability you found in a third-party product during an engagement, decide the disclosure approach and justify it against the alternatives (coordinated vs full vs non-disclosure vs the vendor's bug-bounty/VDP).
4. **Draft a disclosure note.** Write a private, coordinated-disclosure message to a vendor — factual, helpful, proposing a timeline, not a threat.
5. **Reflect.** Describe an ethically tempting situation (you *could* go further, keep data, disclose publicly for credit) and how you would hold the line. Commit it all. In your note, explain why something can be legal and still unethical in this work.

**Try it yourself:** before the lab, answer this honestly — you find a SQL injection that would let you dump a million real users' data. How much do you extract to prove it? If your answer is "the minimum that demonstrates the flaw, and not one record more," you have the instinct the whole lesson is about.

## Common mistakes

- **Exploiting further than needed.** Dumping a whole database to "prove" an injection exposes real people for no added value. Demonstrate, then stop.
- **Keeping sensitive data "for the report".** A screenshot of real PII in your notes is a breach you created. Record location and severity, never the data itself.
- **Treating a live breach as a normal finding.** Evidence of an existing compromise is an emergency — call the client immediately, out of band, don't bury it in next week's report.
- **Disclosing publicly for credit.** Dropping an exploit or PoC before the owner can fix it arms attackers and betrays the people at risk. Coordinate.
- **Exaggerating or hiding findings.** Inflating severity to impress, or quietly dropping an awkward finding, corrupts the decisions the client makes from your report.
- **"It was legal, so it was fine."** Authorization permits the action; ethics governs how far you take it and what you do with what you learn. Legal is the floor, not the ceiling.

## Go deeper

Responsible (coordinated) disclosure exists because vulnerabilities create a race: once a flaw is known, defenders need time to fix and deploy, while attackers need only minutes to exploit. Disclosing privately to the owner first, with a reasonable window, tips that race toward the defenders — the fix can be ready before the details are public. Full disclosure (publishing immediately) is sometimes argued for when a vendor ignores reports, because public pressure forces action, but it unambiguously arms attackers in the interim, so it is an ethical last resort, not a default. Many organisations now publish a **vulnerability disclosure policy (VDP)** or run a **bug-bounty program** precisely to give researchers a sanctioned, safe channel — reporting through one is both the responsible and the legally safest route.

The handling of an *existing-breach* discovery deserves special emphasis because it is where testers most often freeze. You went in to run a test and you have stumbled into a real, possibly ongoing, compromise. The instinct to "keep testing and note it" is wrong on two counts: the client may be actively losing data right now and needs to start incident response immediately, and your continued poking can overwrite logs and contaminate the evidence a real investigation will need. The correct move — stop, preserve, escalate out of band at once — treats the situation as what it is: no longer a test, but an incident. Recognising that shift in real time is a mark of a mature tester.

Finally, the reason ethics matters so much in this field specifically is the asymmetry of the access. A client hands a tester, often a near-stranger, the ability to see and do almost anything on their systems — the same access an attacker would kill for. There is frequently no practical way for the client to verify that the tester only looked at what they should, only kept what they should, and reported everything honestly. The whole arrangement runs on trust, and trust runs on the tester's internal ethics when no one is checking. This is why the profession treats ethical lapses as more serious than technical mistakes: a technical mistake costs a finding, but an ethical lapse costs the trust the entire field depends on.

Confidentiality extends past the engagement's end, which new testers sometimes underestimate. What you saw on a client's systems does not become a war story to tell, a screenshot for your portfolio, or a detail dropped at a conference:

```text
confidentiality after the engagement
- don't retain client data, configs, or findings beyond what the contract allows
- don't name the client or describe their specific weaknesses publicly without consent
- a sanitised, permissioned case study is fine; an identifiable "here's how I owned
  Company X" is a breach of trust (and often of contract)
- when in doubt, ask the client what you may share — the default is nothing
```

The reason these habits matter so much is that an offensive-security practitioner's reputation is, in the end, their whole career. The field is smaller than it looks, clients talk to each other, and the one thing that cannot be recovered once lost is the belief that you can be trusted with deep access and will do the right thing with it. Technical skills can be taught and improved at any point; a reputation for mishandling data, disclosing carelessly, or shading the truth in a report follows you and closes doors that skill cannot reopen. Investing in ethical habits early is therefore not idealism — it is the most practical long-term career move available in this profession.

## Check yourself

1. How can something be legal but still unethical in offensive security? **Answer:** Authorization makes an action legal, but ethics governs how far you take it and what you do with what you learn — e.g. you may be authorized to test, but dumping real users' data beyond what proves the flaw, or keeping it, is unethical.
2. You find a SQL injection exposing a million real records. How much do you extract? **Answer:** The minimum that demonstrates exploitability (often a count or one non-sensitive record), then stop — exposing real people's data beyond that is harm with no added value.
3. What is coordinated (responsible) disclosure? **Answer:** Reporting a vulnerability privately to the party who can fix it, giving a reasonable window to do so, and only disclosing publicly afterward (if at all), coordinated with the owner — so the flaw gets fixed without arming attackers first.
4. You find evidence the client was already breached before your test. What do you do? **Answer:** Stop active testing there, preserve what you observed, and contact the client immediately out of band — it is a live incident, not a normal finding, and continuing could contaminate evidence.
5. Why does the profession treat ethics as seriously as the law? **Answer:** The work grants access the client usually cannot verify you used properly, so the whole arrangement runs on trust; an ethical lapse breaks the trust the entire field depends on, not just one engagement.

## Your variation

Write a short code of conduct for yourself as an offensive-security practitioner — five to seven lines you would be willing to be judged against. Include at least one line about handling data you were not meant to see. Commit it with your ethics work.

## Workplace note

Professional ethics and responsible disclosure are what make an offensive-security practitioner *trustworthy*, which in this field matters as much as being *capable*. Clients grant testers extraordinary access precisely because they trust them to minimise harm, respect what they see, report honestly, disclose responsibly, and treat the genuinely sensitive as the emergency it is — and they often cannot verify any of it, so the tester's own ethics are the real control. An engineer who internalises these principles, and holds the line even when the law would not stop them and no one is watching, is someone the profession and its clients can rely on. That reliability, built one honest, restrained decision at a time, is the foundation of a career in this work.
