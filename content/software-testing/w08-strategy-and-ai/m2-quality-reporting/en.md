---
id: m2-quality-reporting
lang: en
title: "Reporting quality to managers"
minutes: 180
outcomes:
  - "Summarise quality status for decision-makers."
  - "Choose metrics that inform, not mislead."
  - "Make a clear ship / no-ship recommendation."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Is it safe to ship? Tell the managers.

After a test cycle, managers need one clear answer: is the portal safe to ship, and what is the risk? Write a **quality report** that gives them the status, the evidence, the open risks, and your recommendation — readable in two minutes, honest about what is and is not covered.

## Concept

A quality report is for a decision-maker, not a tester. It has:

- **Verdict up front**: ship / ship-with-known-issues / do-not-ship, in the first lines.
- **What was tested** (and what was not): scope and coverage, so confidence is calibrated.
- **Results**: tests run/passed/failed by area; critical journeys status; performance and security headlines.
- **Open bugs by severity**: especially any high-severity still open, with impact.
- **Risks**: what could still go wrong and how likely/impactful.
- **Recommendation**: your honest call and the conditions (e.g. "ship once bug #123 is fixed").

**Metrics that inform, not mislead**: "95% of tests pass" is meaningless if the 5% failing are the payment tests. Report by **risk and impact**, highlight the critical, and never hide a known high-severity bug behind a green percentage. Honesty is the whole value — a report that oversells readiness destroys trust the first time something breaks in production.

## Watch it done

Patrick writes the report: verdict "ship-with-known-issues" up top; scope and coverage; critical journeys all green; one medium bug open (cosmetic, logged); performance ready-with-one-fix; no open high-severity. Recommendation: ship after the one perf fix, with the cosmetic bug tracked. Managers decide in two minutes, with the real risks in front of them.

## Lab

1. After a test cycle on the portal, write `QUALITY-REPORT.md`: verdict first, what was/was not tested, results by area, open bugs by severity, risks, and a clear recommendation with conditions.
2. Choose metrics that inform (highlight critical-journey and high-severity status; avoid misleading aggregate percentages).
3. Keep it to one page, honest and decision-ready. Commit.

## Your variation

Write the same status two ways — an honest version and a "spin" version that hides a high-severity bug behind a 95%-pass headline — and explain in a sentence why the spin version will eventually cost the team more.

## Workplace note

The quality report is where QA speaks to the business. A tester who reports honestly, leads with the verdict, and uses metrics that inform rather than flatter is trusted with ship decisions — and trust, once, is worth more than any green dashboard.
