---
id: m1-the-troubleshooting-method
lang: en
title: "The troubleshooting method"
minutes: 150
outcomes:
  - "Follow a repeatable seven-step troubleshooting method."
  - "Ask good questions before touching anything."
  - "Record a fault in a structured log entry."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Stop guessing

Yesterday someone reinstalled Windows on a PC whose only problem was a loose cable. We lost half a day. From now on everyone on the desk follows one method and writes it down.

## Concept

Experienced technicians look fast because they follow a method without thinking about it. KFL's seven steps:

1. **Identify the problem.** Ask the user: what exactly happens, since when, what changed (updates, new devices, moves), does it happen to others? Reproduce it if you can. Back up data before you change anything risky.
2. **Form a theory** of the most likely cause. Start with the simple and the common: power, cables, full disks, recent changes. "Question the obvious."
3. **Test the theory.** Swap the cable, check the disk space, look at the log. If the test fails, form a new theory, or **escalate** when it is beyond your skill or permission.
4. **Plan the fix** and its risks. Some fixes need approval (a change) or a time when the user is not working.
5. **Implement** the fix.
6. **Verify** the whole system works and the user agrees. Ask: could this happen again? Can we prevent it?
7. **Document** findings, actions and outcome in the ticket, and in the KB if it will recur.

**Divide and conquer**: change one thing at a time; test halfway along a chain (is it the PC, the cable, the switch, or the server?).

**The log entry**: KFL uses six fields in every troubleshooting note: **Symptom, Theory, Test, Result, Fix, Verified**. When a theory fails, add another Theory/Test/Result before the Fix.

**Safety first**: unplug power before opening a case, use an antistatic strap or touch bare metal, never open a power supply or a monitor (they hold dangerous charge even when unplugged), and lift heavy equipment with help.

**Interactive:** Seven steps. Three PCs in dispatch restart every afternoon. Go round the loop until the theory holds.

## Watch it done

Ama takes T13 (dispatch PCs restarting). Identify: three PCs, same room, afternoons, started two weeks ago when the air conditioner broke. Theory 1: overheating. Test: hardware monitor shows CPU at 96 C at 15:00. Result: confirmed. Plan: clean and add a desk fan today, ask facilities to repair the air conditioner. Implement, verify next afternoon: no restarts, 71 C. Document in the ticket.

## Lab

1. Run `lil-check seed its-m2`. Put the shuffled steps in `ITS/M2/method-steps.csv` in order: write the letters, comma-separated, in `ITS/M2/method-order.txt`.
2. Pick a real fault you or someone you know had (or T03 from U1). Write `ITS/M2/first-log.md` with a `##` heading and the six fields (`Symptom:`, `Theory:`, `Test:`, `Result:`, `Fix:`, `Verified:`).
3. Run `lil-check its-m2-m1`.

## Your variation

For the same fault, write the five questions you would ask the user first, in order.

## Check

Answer the questions in this Mission's check.

## Workplace note

Interviewers for support roles often give a fault and watch how you think. Saying the method out loud, step by step, is what they are looking for.
