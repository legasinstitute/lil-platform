---
id: m2-web-depth
lang: en
title: "Authentication, access control and logic testing"
minutes: 150
outcomes:
  - "Test authentication and access control."
  - "Test for business-logic flaws."
  - "Find what scanners can't."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Test the things tools can't

The most serious web weaknesses are often in authentication, access control and business logic — and scanners can't find them. Learn to test these by hand on your lab app: broken access control (reaching others' data), authentication weaknesses, and logic flaws — the high-impact findings that require a human.

## Concept

The highest-impact web weaknesses are frequently in **authentication** (can you bypass or weaken login?), **access control** (can one user reach another's data or admin functions — broken access control, the #1 web risk), and **business logic** (can you abuse the app's intended workflow — e.g. manipulate a process, skip a step, exploit a race). These require **human testing**: scanners don't understand what 'should' be allowed or how a workflow is meant to work, so they miss these entirely. You test them by hand on your **lab app** — trying to access what you shouldn't, abuse the logic, bypass controls — which is exactly the attacker's most productive avenue and the defender's hardest thing to catch. These findings are usually the most serious in a report, and finding them is what makes a human tester valuable beyond any tool.

## Watch it done

Mustapha tests the lab app's access control by hand: logged in as one user, he tries to reach another's data — and succeeds (broken access control). He abuses a workflow to skip a step it shouldn't allow. 'No scanner finds these,' he says. 'They don't know what should be allowed. These logic and access-control flaws are usually the worst findings — and the whole reason a human tester beats a tool.'

## Lab

1. On your lab app, test authentication for weaknesses (bypass, weak controls).
2. Test access control by hand (try to reach other users' data/functions — IDOR, privilege).
3. Test for business-logic flaws (abuse the intended workflow).
4. Commit the findings, noting these require human testing.

## Your variation

Explain why business-logic and access-control flaws are invisible to automated scanners and need a human.

## Workplace note

Testing authentication, access control and business logic by hand finds the most serious web weaknesses — the ones scanners can't. It's exactly where a human tester earns their value, and where the highest-impact findings (and the defender's hardest problems) live.
