---
id: m4-defence
lang: en
title: "Capstone defence"
minutes: 90
outcomes:
  - "Present a technical tool clearly to technical and non-technical listeners in five minutes."
  - "Answer questions on design, testing, security and limits honestly."
  - "Reflect on feedback and plan next steps in your LIL path."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Your defence slot

Your defence is booked: 15 minutes with me and a LIL tutor. Five minutes of demo, ten minutes of questions. Show it working, explain your choices, and be honest about what it does not do.

## Concept

**The five-minute demo**

1. **The problem** in one sentence, for Mariama.
2. **Live run** for a date: show the report.
3. **One thing that goes wrong**: missing logs or a failing host, and how the tool handles it.
4. **How it is built and tested**: repository, a pull request, CI passing.
5. **Limits and next steps.**

Practise with a timer. Have a recording ready in case the live demo fails (say so if you use it).

**Answering questions**

- Listen to the whole question; repeat it if unclear.
- Answer directly, then give the reason.
- "I don't know, but here is how I would find out" is a strong answer; bluffing is not.
- Link answers to evidence: a test, a log, a line of code.

**Typical questions:** Why this structure? How do you know section 2 is correct? What happens if the database is locked? Where do secrets live, and who can read them? What would break at ten times the data? What would you change for a real server?

**Assessment** follows the capstone rubric: correctness, robustness and security, tests and CI, Git practice, documentation, and the defence itself (clarity, honesty, depth).

**Interactive:** The five-minute demo. Five minutes, five parts. See what each minute must do and how a good answer sounds.

## Watch it done

A recorded mock defence (with permission, from a previous cohort): the learner's live demo hits a network timeout, she switches calmly to the "missing data" path she had planned, explains it, and later answers "I didn't test on Windows; here's what I expect would break and how I'd check." The panel scores her highly for honesty and handling.

## Lab

1. Book your defence slot through the course page.
2. Rehearse twice with a timer; record one rehearsal for yourself.
3. Prepare a one-slide or one-page summary (optional) and a backup recording of your demo.
4. Defend. Afterwards, write `CC/W10/reflection.md`: three things that went well, two to improve, and which LIL path you will take next and why.
5. Run `lil-check cc-w10-m4` (checks your reflection file), then the course final check.

## Your variation

Write the answer you would give to: "Your tool reads the API token from an environment variable. Who else on that server can read it, and how would you reduce that?"

## Check

Answer the questions in this Mission's check, then the course final check.

## Workplace note

Explaining your work to a mixed audience, defending decisions with evidence, and admitting limits are everyday professional skills: in design reviews, change boards, incident reviews and job interviews. Your capstone, its repository and your defence recording (if you choose to keep it) become portfolio evidence for employers.
