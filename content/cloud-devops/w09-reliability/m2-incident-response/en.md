---
id: m2-incident-response
lang: en
title: "Incident response: when it breaks at 2am"
minutes: 120
outcomes:
  - "Run a structured incident response."
  - "Communicate during an incident."
  - "Write a blameless postmortem."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Handle outages like a professional

Outages happen; what separates teams is how they respond. Learn structured incident response — roles, communication, mitigation-before-root-cause — and write a blameless postmortem for a (simulated) KFL incident that turns a bad day into a lasting improvement.

## Concept

Incident response is a practised procedure, not improvisation. Key ideas: **roles** (an incident commander who coordinates, not everyone debugging at once), **communicate** clearly and often (status, impact, ETA), **mitigate first** (stop the bleeding — roll back, failover — before hunting root cause), and afterward write a **blameless postmortem**: what happened, timeline, impact, root cause, and — crucially — the systemic fixes, focusing on *how the system let this happen*, not who to blame. Blame hides the truth; blamelessness surfaces it so the same failure can't recur. This is how reliable organisations learn.

## Watch it done

Mohamed runs a simulated incident: declares it, takes the commander role, mitigates by rolling back (using his W4 rollback), communicates status, then investigates. Afterward he writes a blameless postmortem with a timeline and three concrete fixes. 'We don't ask who broke it,' he says. 'We ask how the system allowed it — and fix that.'

## Lab

1. Define an incident-response procedure for KFL (roles, communication, mitigate-first).
2. Run through a simulated incident on your stack (detect, mitigate, resolve).
3. Write a blameless postmortem: timeline, impact, root cause, systemic fixes.
4. Commit the procedure and the postmortem.

## Your variation

Add a 'detection' reflection: how long until your monitoring (W8) would have caught this, and how to detect it faster next time.

## Workplace note

Structured incident response and blameless postmortems are what let organisations survive outages and get more reliable over time. The blameless culture is the part that's hardest and matters most — it's how teams learn instead of hide.
