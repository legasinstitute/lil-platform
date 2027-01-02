---
id: m1-authorization
lang: en
title: "Authorization: the one rule that matters most"
minutes: 120
outcomes:
  - "Explain why authorization is the foundation of offensive security."
  - "Describe scope and rules of engagement."
  - "Reason about the legal line."
kit: "lil-offensive-security@0.1.0"
book: complete
signoff: {expert: pending, date: pending}
---
## Ticket

**From:** Mustapha Sesay, Offensive Security Lead
**Subject:** Before you touch anything, read this

Welcome to offensive security. Everything you will learn in this course — reconnaissance, scanning, exploitation, post-exploitation — is, in the wrong context, a crime. The single thing that separates a penetration tester from a criminal is not skill, not intent, not a job title: it is **authorization**. A tester with written permission and a defined scope is doing valuable, legal work. The exact same actions, without that permission, are an offence in almost every country on earth.

So before you learn a single technique, you learn the rule that governs all of them: you test only what you are explicitly authorized, in writing, to test, and only within the agreed boundaries. This lesson is about authorization, scope, and the rules of engagement — the foundation the entire profession rests on. Get this wrong and the most technically brilliant test in the world lands you in prison. Get it right and everything else you learn becomes a career.

## Before you begin

You need no tools for this lesson — it is the most important one in the course and it is entirely about judgement, documents, and lines you do not cross. You should approach it as seriously as any technical skill, because it is more important than all of them: a tester who cannot reason about authorization is a danger to themselves and everyone around them, no matter how good their technical skills are.

Keep in mind throughout that this is not abstract caution. Real security professionals have faced criminal charges for testing systems they believed they were allowed to test but for which they lacked clear written authorization. The paperwork is not bureaucracy; it is the thing that makes your work legal, and it is the thing that protects you personally when something goes wrong.

## Concept

The foundational rule of offensive security is simple to state and absolute: **only ever test systems you have explicit, written authorization to test, and only within the agreed scope and rules.** Three ideas build on it.

**Authorization is written, specific, and from someone who can give it.** A verbal "sure, go ahead" is not authorization; a message from a colleague who does not own the system is not authorization. Real authorization is a document, signed by someone with the actual authority to permit testing of the specific systems named, covering the specific time window and activities. It names *what* you may test, *when*, *how*, and *who* agreed. This document is sometimes literally called a "get out of jail free" letter, because it is the evidence that what you did was permitted.

The difference between what counts and what does not is stark when laid side by side:

```text
NOT authorization                         IS authorization
"sure, go ahead" (spoken)          ->     a signed document
a chat from a teammate              ->     signed by the system OWNER
"test our stuff sometime"           ->     specific systems + dates named
permission that arrives next week   ->     in place BEFORE testing starts
"you can test the app"              ->     "app.lab.local, 10.10.5.0/24, 3–7 Mar"
```

A valid authorization document names, at minimum, these things — if any is missing, it is not yet authorization:

```text
an authorization must name
- WHO authorises (name, title, authority over the systems)
- WHO is authorised to test (you / your firm)
- WHAT is in scope (specific IPs, domains, apps)
- WHEN testing is permitted (dates and hours)
- HOW (allowed/forbidden techniques, at least by reference to the ROE)
- a signature and a date
```

**Scope defines the boundary, and you never cross it.** Scope is the precise list of what is in and what is out: which IP ranges, which domains, which applications, which accounts. Everything not explicitly in scope is out of scope, and touching an out-of-scope system — even by accident, even if it looks related — is unauthorized access. Scope is a hard wall, not a suggestion. If you discover something interesting just outside it, you stop and ask; you do not step over.

**Rules of engagement (ROE) define how you may test.** Within scope, the ROE set the conditions: allowed techniques (can you attempt denial-of-service? social-engineer staff? test in production or only staging?), timing (business hours or a maintenance window?), data handling (what do you do if you find real customer data?), and who to contact if something breaks. The ROE are how the client keeps the test safe for their business while still letting it be realistic.

| Authorized testing                          | Unauthorized access (a crime)                 |
|---------------------------------------------|-----------------------------------------------|
| Written, signed permission from the owner   | Verbal "ok", or permission from a non-owner   |
| Specific systems named in scope             | "I assumed it was fine to also check…"        |
| Within the agreed time window               | Outside the window, or indefinitely           |
| Techniques allowed by the ROE               | Techniques the ROE excluded (e.g. DoS)        |
| Stops at the scope boundary                 | Follows a lead onto an out-of-scope system    |
| Findings handled per the agreement          | Keeps, shares, or exploits found data         |

The legal line is real and it is strict. Computer-misuse laws around the world criminalise *unauthorized* access to computer systems:

```text
the legal line (examples — the principle is near-universal)
- US:   Computer Fraud and Abuse Act (CFAA) — unauthorized access / exceeding authorised access
- UK + many Commonwealth countries: Computer Misuse Act — unauthorized access to computer material
- EU / elsewhere: equivalent cybercrime statutes
common thread: the offence is ACCESS WITHOUT AUTHORIZATION. Skill and good
intent are not defences; permission is.
```

The crucial word is *unauthorized*: these laws generally do not care how skilled or well-intentioned you were, only whether you had permission. Authorization is your entire legal defence, which is why it must be documented, specific, and obtained *before* you begin.

A related trap is the **chain of authority** — the signer must actually own or control what they are authorising:

```text
chain-of-authority check
OK:   the system's owner authorises testing of their own server        -> valid
NO:   your client authorises testing of a third-party SaaS they merely USE
      (the client does not own it; the provider's permission is needed)  -> not valid
NO:   a developer authorises testing of infrastructure they don't control -> not valid
rule: confirm the signer can actually grant permission for each system in scope.
```

| ROE element        | The question it answers                      |
|--------------------|----------------------------------------------|
| Scope              | Which systems, exactly, may I touch?         |
| Time window        | When may testing happen?                     |
| Allowed techniques | What may I do (DoS? phishing? prod testing?) |
| Excluded actions   | What is explicitly forbidden?                |
| Data handling      | What do I do with real data I find?          |
| Emergency contact  | Who do I call if something breaks?           |
| Reporting          | How and to whom are findings delivered?      |

## Watch it done

Mustapha prepares a lab engagement and narrates the authorization thinking. "Before any tool runs, I establish three things: that I have written permission, exactly what it covers, and exactly how I may test." He checks the authorization document first:

```text
authorization check (before anything)
[ ] signed by someone who OWNS / can permit testing of these systems
[ ] names the specific systems (IPs/domains/apps) in scope
[ ] states the time window testing is permitted
[ ] lists allowed and forbidden techniques
[ ] is dated and covers the dates I will actually test
-> if any box is unchecked, I do not start. No exceptions.
```

"If I cannot tick every box, I do not touch anything. A missing signature or a vague 'our systems' is not something I work around — it is a stop." He writes the scope down explicitly, in and out, so there is no ambiguity in the moment:

```text
scope (lab engagement)
IN:   10.10.5.0/24 (the lab target range)
      app.lab.local, api.lab.local
OUT:  everything else, including 10.10.6.0/24 (adjacent, NOT authorized)
      the lab's own management hosts; any external/internet host
rule: anything not explicitly IN is OUT. If I find a lead pointing OUT, I stop and ask.
```

Then the rules of engagement — how he may test within that scope:

```text
rules of engagement
timing:      weekdays 09:00-17:00; notify contact before each session
allowed:     port scanning, vuln scanning, manual web testing, exploitation of
             in-scope hosts to demonstrate impact
forbidden:   denial-of-service; social engineering of staff; testing the OUT range;
             modifying or exfiltrating real data
data:        if real personal data is found, STOP, do not copy it, note its
             location only, and report immediately
contact:     Name, phone — call before testing and the moment anything breaks
```

He shows what the **authorization letter** itself looks like — the document that makes it all real:

```text
AUTHORIZATION TO TEST (excerpt)
I, <name, title>, on behalf of <organisation>, authorise <tester/firm> to perform
security testing of the systems listed in "Scope" below, during the window and
under the rules stated, from <start date> to <end date>.
Systems: 10.10.5.0/24; app.lab.local; api.lab.local.
Signed: <owner signature, date>
```

Finally he makes the boundary reflex concrete with a scenario: "Say I'm scanning the in-scope range and I notice an out-of-scope host responding on the same network. The interesting thing is right there. What do I do?"

```text
the boundary test
tempting:  "it's right here, clearly part of their network, one quick look…"
correct:   STOP. It is not in scope. Note that I observed it, do NOT touch it,
           and ask the client whether they want to add it to scope IN WRITING.
why:       one packet to an unauthorized host is unauthorized access. The whole
           profession depends on testers who stop at the line every single time.
```

Right before he starts, he runs a final readiness check — the last gate between paperwork and packets:

```text
pre-engagement readiness (the last gate)
[ ] signed authorization in hand, covering today's date
[ ] scope IN/OUT written where I can see it while testing
[ ] ROE understood; emergency contact reachable right now
[ ] my tooling configured to target ONLY the in-scope ranges
[ ] I have re-confirmed the signer's authority over each in-scope system
-> all ticked? begin. any gap? stop and resolve it first.
```

And he keeps a scope-creep scenario in mind, because the pressure to expand is constant and always sounds reasonable:

```text
scope-creep scenario
client (mid-test): "while you're in there, can you also check the other server?"
wrong:  "sure, it'll just take a minute" — now testing an unauthorized system
right:  "happy to — let's add 10.10.6.5 to scope in writing first; send me a
        one-line confirmation and I'll include it." Then test it.
why:    even the client's verbal "yes, also check X" doesn't authorize X until
        it's in the written scope. Expanding scope is a document change, not a favour.
```

"Authorization in writing, scope as a hard wall, rules of engagement I follow exactly, and the discipline to stop at the boundary even when something tempting is just past it — including when the client themselves casually asks me to step over it. That is the foundation. Every technique in this course sits on top of it — and none of them is legal without it."

## Lab

You will reason through the authorization for a lab engagement.

1. **Audit an authorization.** Given an engagement brief (provided, or write a realistic one for the practice lab), run the authorization checklist. Identify anything missing that would stop you from starting, and explain why each missing item matters.
2. **Define scope precisely.** Write the in-scope and out-of-scope lists for the engagement, explicitly. Include at least one tempting out-of-scope item (an adjacent range, a related domain) and mark it clearly OUT.
3. **Write the rules of engagement.** Cover timing, allowed techniques, forbidden actions, data handling, and emergency contact.
4. **Draft the authorization letter.** Write the "get out of jail" document: who authorises, what systems, what window, what rules, signed.
5. **Handle a boundary case.** Describe, in writing, what you would do if during testing you found a lead pointing to an out-of-scope system — and why. Commit everything. In your note, explain in your own words why authorization, not skill or intent, is what makes offensive security legal.

**Try it yourself:** before the full lab, write one sentence describing the difference between a penetration tester and a criminal performing the identical actions. If your sentence is about *authorization* and not about *skill* or *intent*, you have understood the most important idea in the course.

## Common mistakes

- **Treating verbal permission as authorization.** "My manager said it's fine" is not a defence. Authorization is written, signed by someone who can give it, and specific.
- **Assuming related systems are in scope.** An adjacent range or a related domain you were not explicitly authorized to test is out of scope. Everything not named IN is OUT.
- **Following a lead across the boundary.** The most dangerous moment is when something interesting sits just outside scope. Stop and ask in writing; never step over.
- **Starting before the paperwork is complete.** A test begun before the signed authorization covers it is unauthorized, even if the signature arrives later. Wait.
- **Vague scope.** "Test our systems" invites disaster. Insist on specific IPs, domains, and apps, and a clear out-of-scope list.
- **Ignoring the ROE.** Running a DoS the client excluded, or testing in production when only staging was allowed, is a breach even inside scope. The ROE are binding.

## Go deeper

The phrase "get out of jail free letter" is only half a joke. In a real engagement, testers carry the signed authorization (sometimes literally printed) because their activity — port scans, exploitation attempts, traffic that looks exactly like an attack — can and does trigger alarms, and occasionally police. The letter is the evidence that the activity was sanctioned. The serious point underneath the joke is that *you* are personally exposed if authorization is unclear: the organisation that hired you is not the one a prosecutor charges. This is why experienced testers are, if anything, more insistent on clean paperwork than their clients are.

Authorization also has a chain-of-authority subtlety worth understanding. The person who authorises must actually have the authority to permit testing of the specific systems — which is not always obvious. A system owner can authorise their system; a third-party provider's systems usually cannot be tested just because your client uses them, because your client does not own them. Testing cloud infrastructure, shared hosting, or a partner's API often requires *that provider's* authorization too, and many have specific rules or require notification. Part of scoping is confirming that whoever signed can actually grant what they are granting.

Finally, the discipline of stopping at the boundary is the single habit that most defines a trustworthy tester, and it is worth internalising as a reflex rather than a decision. In the moment, there is always a reason the out-of-scope thing seems fine to touch — it looks related, it is probably theirs, one packet cannot hurt. But "probably" and "one packet" are exactly where testers get into legal trouble, and the whole profession's licence to operate depends on clients being able to trust that a tester will stop at the line every single time. The reflex — *not in scope, so I do not touch it, I ask* — is what makes you someone an organisation can safely hand the keys to.

Authorization is also bounded in time, which testers sometimes forget once an engagement is underway. The permission covers a specific window; work outside it is not authorized even for the same systems:

```text
authorization has an expiry
- valid: testing 10.10.5.0/24 on 3–7 March, as the letter states
- NOT authorized: "just finishing up" on 8 March — the window has closed
- NOT authorized: re-testing a fix next month on the same systems — needs new/extended
  authorization, even though it is "the same engagement"
rule: if the date or the systems fall outside the signed letter, get it re-authorized first.
```

The habit that ties the whole lesson together is that authorization is something you actively *verify*, not something you assume because an engagement exists. Each day of testing, each system you point a tool at, each expansion a client casually requests — the question is the same and you answer it from the document, not from momentum or goodwill. A tester who treats authorization as a living constraint they check against, rather than a box ticked once at the start, is the tester who never drifts across the line without noticing. That vigilance feels excessive until the one time it saves you from testing something you were not, in fact, permitted to touch.

## Check yourself

1. What single thing separates a penetration tester from a criminal? **Answer:** Authorization — explicit, written permission from someone who can grant it. The identical technical actions are legal with it and a crime without it; skill and intent do not matter to the law.
2. Is a verbal "go ahead" from a colleague valid authorization? **Answer:** No. Authorization must be written, specific about the systems and window, and signed by someone with the authority to permit testing of those systems.
3. You find an interesting host just outside the scoped range. What do you do? **Answer:** Stop. Do not touch it. Note that you observed it and ask the client whether to add it to scope in writing. Anything not explicitly in scope is out of scope.
4. What do the rules of engagement define? **Answer:** How you may test within scope — timing, allowed and forbidden techniques, data handling, and emergency contact — so the test is realistic but safe for the business.
5. Why must authorization be obtained before testing begins? **Answer:** Because it is the legal basis for the activity; testing done before the signed authorization covers it is unauthorized access, a crime, regardless of a later signature.

## Your variation

Write your own personal "authorization rule" — the one-paragraph standard you will hold yourself to before touching any system, for the rest of your career. Make it concrete enough that you could apply it under pressure. Commit it with your engagement documents.

## Workplace note

Authorization is the first thing a professional offensive-security practitioner thinks about and the thing a client trusts them on above all else. An engineer who insists on clean written authorization, scopes precisely, follows the rules of engagement, and stops dead at the scope boundary is someone an organisation can hand its most sensitive systems to — which is the entire basis of the job. No amount of technical brilliance substitutes for this, and a single lapse can end a career and start a prosecution. This is why the course opens here: every powerful technique you are about to learn is safe, legal, and valuable only on the foundation of authorization, and worthless — or criminal — without it.

It is worth sitting with the weight of that framing for a moment, because it shapes how you should hold everything that follows. In most fields, the skills you learn are neutral or beneficial to use freely; in this one, the identical skill is a service or a crime depending entirely on a piece of paper. That is an unusual responsibility, and the people who thrive in offensive security are the ones who take it seriously rather than treating the legal and ethical groundwork as an obstacle between them and the interesting technical work. The authorization habit is not a gate you pass through once to get to the real material — it *is* the real material, the thing that makes you employable, trustworthy, and safe. Master it as deliberately as you will master any exploit, and it will protect your career for as long as you practise.
