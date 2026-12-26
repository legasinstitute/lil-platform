---
id: m2-exploratory-testing
lang: en
title: "Exploratory testing"
minutes: 150
outcomes:
  - "Test without a script, guided by charters."
  - "Take notes that make exploration repeatable."
  - "Find bugs scripted tests miss."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Go off-script and break it

Scripted cases check what we thought of. **Exploratory testing** finds what we did not — the weird combinations, the surprising flows. Spend focused sessions exploring the portal with a goal, and show me what you found and how, so it is not just random clicking.

## Concept

**Exploratory testing** is simultaneous learning, designing and running tests — but *disciplined*, not aimless. The unit is a **charter**: a short mission for a time-boxed session.

> Charter: explore the **checkout/pay flow** with **invalid and interrupted inputs** to discover **failures in error handling**. Time-box: 45 minutes.

During the session you take **session notes**: what you tried, what you observed, bugs found, questions raised, and ideas for more testing. Heuristics help you think of what to try — e.g. **CRUD** (create/read/update/delete each entity), **boundaries**, interrupt the flow (back button, refresh, double submit), bad data, slow/zero network, different roles. Exploration is strongest on new, risky or changed areas — exactly where scripted cases are thinnest.

It is a skill, not a free-for-all: a good session has a charter, notes you could hand to someone else, and bugs with repro steps.

## Watch it done

Patrick charters a 45-minute session on the pay flow with interrupted inputs. He pays, hits back mid-flow, refreshes, submits twice, pays with an expired card, pays offline. He logs each: the double-submit creates two payments (serious), the back-button leaves the UI in a stale state. His notes let another tester repeat the exact exploration.

## Lab

1. Write three **charters** for risky areas of the portal (e.g. pay, login/session, track with odd inputs), each time-boxed.
2. Run each session; take **session notes** (tried / observed / bugs / questions / follow-ups). Use heuristics to drive what you try.
3. Turn the bugs you find into proper reports (week 1). Commit the charters, notes and reports.

## Your variation

Pair with someone (or your past self): hand your session notes to another person and see if they can repeat your exploration and find the same issues — good notes make it possible.

## Workplace note

Exploratory testing is where many of the most serious, surprising bugs are caught — and skilled exploratory testers are highly valued because automation can only check what someone already thought of. Charters and notes are what make it a professional practice, not guessing.
