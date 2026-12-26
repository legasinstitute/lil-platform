---
id: m1-what-testing-is
lang: en
title: "What testing is (and is not)"
minutes: 150
outcomes:
  - "Explain why we test and what testing can and cannot prove."
  - "Apply the seven testing principles."
  - "Tell verification from validation, and QA from QC."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma, QA Lead (Freetown)
**Subject:** Why we test at all

Developers here think testing means "click around and see if it works". That is why bugs reach customers. Before you touch a tool, understand what testing really is: finding where software fails *on purpose*, and giving the team evidence about quality. Write me a short briefing that sets the team straight.

## Concept

**Testing** is the disciplined search for the difference between what software *does* and what it *should do*. Two truths shape everything:

- Testing can show the **presence** of bugs, never their **absence**. You can prove something is broken; you can never prove it is perfect. So you test the places failure matters most.
- **Exhaustive testing is impossible** — there are too many inputs. So you test *smart*: risk-based, with techniques (next week) that get the most coverage from the fewest cases.

The **seven ISTQB principles** in plain terms: testing shows presence not absence; exhaustive testing is impossible; test **early** (a bug found in design costs far less than one found in production); defects **cluster** (a few modules hold most bugs); the **pesticide paradox** (the same tests stop finding new bugs — vary them); testing is **context-dependent** (a bank app is tested differently from a game); and the **absence-of-errors fallacy** (software with no known bugs can still be useless if it solves the wrong problem).

**QA vs QC**: *Quality Assurance* is building the process so quality happens (reviews, standards, CI); *Quality Control* is checking the product (running tests). **Verification** ("did we build it right?") vs **validation** ("did we build the right thing?").

## Watch it done

Patrick reviews a release that "passed testing" but broke on a phone number with a leading zero — because testing only used tidy inputs (pesticide paradox) and never the risky edge. He writes the team a one-pager: we test to find failures early where they cost most, we cannot prove perfection, so we test by risk with real edge cases — and QA is everyone's job, not a gate at the end.

## Lab

1. Write `testing-briefing.md` for the KFL team: what testing is and is not, the seven principles in your own words with a KFL example for each, and QA vs QC / verification vs validation.
2. Add three concrete examples from the portal where "it worked on my machine" would miss a real bug.
3. Commit.

## Your variation

Find a recent real-world software failure (a brief news search) and explain which testing principle, if applied, would most likely have caught it.

## Workplace note

Testers who can explain *why* and *how much* to test — risk-based, early, with evidence — are trusted to shape a team's quality, not just run scripts. This thinking is what separates a QA professional from someone who clicks around.
