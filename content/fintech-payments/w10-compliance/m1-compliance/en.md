---
id: m1-compliance
lang: en
title: "KYC, AML and financial regulation basics"
minutes: 150
outcomes:
  - "Explain KYC and AML at a practical level."
  - "Describe why financial regulation exists."
  - "Reason about compliance in system design."
kit: "lil-fintech-payments@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Adama Turay
**Subject:** Understand the rules money systems must follow

Financial systems are heavily regulated — for good reasons. Learn the basics every builder must understand: KYC (knowing who your customers are), AML (preventing money laundering), and why these rules exist, so you can build systems that can comply rather than ones that make compliance impossible.

## Concept

Money systems operate under **regulation** designed to prevent crime and protect people. Two concepts every builder must grasp: **KYC (Know Your Customer)** — verifying who customers are (identity verification), so the system isn't used anonymously for crime; and **AML (Anti-Money Laundering)** — detecting and preventing the use of the system to launder criminal proceeds (monitoring for suspicious patterns, reporting obligations). These exist because financial systems can be abused for serious harm (fraud, laundering, terrorism financing), and regulators require providers to guard against it. You don't need to be a compliance lawyer, but you must **build systems that can comply**: that can verify identity, monitor and report suspicious activity, and produce the records regulators require — rather than systems that make compliance impossible (no identity records, no audit trail). Understanding this shapes how you design, so compliance is possible by design.

## Watch it done

Adama explains the why: 'Money systems get abused for laundering, fraud, worse. That's why KYC — knowing who your customers are — and AML — spotting and reporting suspicious money movement — are required.' She stresses the builder's job: 'You're not the lawyer, but you must build so compliance is possible: verify identity, monitor patterns, keep records. Build it in from the start, because retrofitting compliance into a system that can't support it is a nightmare.'

## Lab

1. Explain KYC and AML at a practical level and why they exist.
2. Describe what financial regulation requires of a money system (identity, monitoring, records/reporting).
3. Explain how to build so compliance is possible by design (rather than impossible).
4. Commit the write-up.

## Your variation

Explain why building compliance capability in from the start is far easier than retrofitting it into a system that can't support it.

## Workplace note

Understanding KYC, AML and why financial regulation exists is essential for anyone building money systems — so they can build systems that can comply rather than ones that make compliance impossible. Designing for compliance from the start is a practical necessity in regulated financial software.
