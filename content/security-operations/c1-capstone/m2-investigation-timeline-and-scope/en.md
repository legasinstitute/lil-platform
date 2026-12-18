---
id: m2-investigation-timeline-and-scope
lang: en
title: "Investigation, timeline and scope"
minutes: 480
outcomes:
  - "Reconstruct the attack across web, process, authentication, DNS and cloud logs."
  - "Build a UTC timeline that converts every clock correctly."
  - "Scope hosts, accounts and infrastructure exactly, with evidence."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** What happened, in order, and how far did it go?

The incident commander needs the full story by the end of the week. Build the timeline from first contact to the attacker's last action, and the exact scope. No guessing: if a step is assessed rather than seen, say so.

## Guidance

This Mission has no worked example. Use what you learned: S1 (log sources), S2 (DNS tunnelling), S4 (scoping and timelines), S5 (pivoting). Questions to drive the investigation:

- How did the attacker get code running on the portal? What did they read first?
- How did they become root? Which misconfiguration allowed it?
- How did they move to the database server, and with which credential?
- How did customer data leave? By which channel, and how much?
- What did they do in AWS, with which identity, and what did they leave behind?
- Where else did they establish persistence?

Rules: Work alone. You may use course notes, documentation and your own earlier work. AI tools may draft text only under your S6 policy; you must disclose any use and you are accountable for every claim.

## Lab

1. Write `SOC/CAP/m2/timeline.csv` (`utc_time,host,source,event,attack`) with every key event from first upload to the last persistence action.
2. Write `SOC/CAP/m2/scope.csv` (`type,value,evidence`; types host, account, ip, domain, cloud).
3. Keep your queries in `SOC/CAP/m2/queries.md` so the panel can see how you found each event.
4. Run `lil-check soc-cap-m2`.

## Check

Answer the questions in this Mission's check.

## Workplace note

Investigations at this depth, across on-premises and cloud evidence, are what intermediate SOC and incident response roles do every week.
