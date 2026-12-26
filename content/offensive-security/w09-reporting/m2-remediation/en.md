---
id: m2-remediation
lang: en
title: "Remediation: turning findings into fixes"
minutes: 120
outcomes:
  - "Write effective remediation."
  - "Prioritise fixes by risk and effort."
  - "Help the client actually fix things."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Make findings genuinely fixable

A finding only helps if it gets fixed. Learn to write effective remediation — specific, actionable fixes for each finding — and to help the client prioritise by risk and effort, so your report leads to real security improvement, not a document that sits on a shelf.

## Concept

**Remediation** is the advice that turns a finding into a fix — and it's where a report either drives improvement or gets ignored. Good remediation is **specific and actionable** (not 'fix the SQL injection' but 'use parameterised queries here'; not 'harden the server' but the concrete steps), addresses the **root cause** (not just the one instance), and is realistic for the client. You also help the client **prioritise** — by **risk** (fix the dangerous things first) and **effort** (quick high-impact wins vs long projects), so they know where to start. The most useful reports give a clear remediation roadmap: fix these critical things now, these soon, these over time. This connects offensive work directly to defence: your findings exist to be fixed, and remediation is how that happens. Vague remediation wastes the whole test.

## Watch it done

Mustapha writes remediation for each finding: specific fixes, root-cause not just the instance, realistic for the client — then a prioritised roadmap (these critical fixes now, these soon). 'A finding without a good fix is just bad news,' he says. 'Specific, actionable remediation, prioritised by risk and effort, is what turns the report into real improvement. That's the point of the whole thing.'

## Lab

1. Write specific, actionable remediation for a set of findings (root cause, not just the instance).
2. Prioritise the fixes by risk and effort.
3. Produce a remediation roadmap (now / soon / over time).
4. Commit the remediation and roadmap.

## Your variation

Explain why addressing the root cause (not just the reported instance) prevents the finding from recurring.

## Workplace note

Effective, prioritised remediation is what turns a penetration test into real security improvement — it's where offensive work delivers defensive value. Reports with specific, actionable, prioritised fixes get acted on; those with vague remediation are wasted.
