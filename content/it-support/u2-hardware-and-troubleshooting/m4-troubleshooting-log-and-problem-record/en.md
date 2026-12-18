---
id: m4-troubleshooting-log-and-problem-record
lang: en
title: "Troubleshooting log and problem record (module proof)"
minutes: 240
outcomes:
  - "Document several faults consistently."
  - "Find the root cause behind repeated incidents."
  - "Write a problem record with workaround and permanent fix."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Why does dispatch keep restarting?

We have closed 21 "PC restarted by itself" incidents this quarter and they keep coming. Close the loop: write proper logs for the faults you fixed this week, then open a problem record and find the real cause. This is your module proof.

## Concept

An **incident** is fixed when the user can work again. A **problem** is the unknown **root cause** behind one or more incidents. Problem management asks "why does this keep happening?" so incidents stop.

**Finding the pattern**: sort and filter the incident history (U2 is a good time to reuse your Calc skills). Look for what repeated incidents share: the same model, department, time of day, software version, location. Then compare with other evidence, such as temperature logs.

**Problem record (KFL template)**
- **Summary**: one or two sentences.
- **Affected**: which devices, users, services; how many incidents.
- **Root cause**: what is really causing it, with the evidence.
- **Workaround**: what users or the desk can do now to reduce harm.
- **Permanent fix**: what will stop it for good, who owns it, and when. Some fixes are changes needing approval.

A **known error** is a problem whose cause and workaround are known: link it in the KB so the desk can handle new incidents quickly.

**Visual:** the step-through "From incidents to root cause" shows filtering the history, then matching restart times with temperatures.

## Watch it done

Ama filters `incident-history.csv` for "restarted": every row is model KFL-DT300 in Dispatch, between 14:00 and 16:59. In `dispatch-temps.csv` the CPU rises from 61 C at 08:00 to 93 C at 16:00 as the room warms. Root cause: overheating of the DT300s in a hot room with failing air conditioning. Workaround: clean the PCs and save work often in the afternoon. Permanent fix: repair the air conditioning and add dust filters; facilities owns it, due end of month.

## Lab

1. Write `ITS/M2/troubleshooting-log.md` with at least five `##` entries (for example five of the seven cases), each with the six fields.
2. Analyse `ITS/M2/incident-history.csv` and `ITS/M2/dispatch-temps.csv`.
3. Write `ITS/M2/problem-record.md` with the five headings: Summary, Affected, Root cause, Workaround, Permanent fix.
4. Run `lil-check its-m2-m4`, then submit for tutor review.

## Your variation

Draft the KB article for the known error so the desk can answer new restart tickets in two minutes.

## Check

Answer the questions in this Mission's check.

## Workplace note

Moving from fixing incidents to removing their causes is how support technicians become systems administrators. A clear problem record is strong portfolio evidence.
