---
id: m1-checking-ais-analysis
lang: en
title: "Checking AI's analysis"
minutes: 180
outcomes:
  - "Recognise how AI tools make analysis errors."
  - "Verify AI claims against the data."
  - "Spot invented numbers and causal overreach."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** The AI summary

Someone pasted our data into an AI assistant and got a confident summary (`ai-claims.csv`). Check every claim against the data.

## Concept

AI assistants can write code, suggest charts and summarise data, but they make characteristic mistakes:
- **Invented or wrong numbers** (fluent but false), especially when the data is long or truncated.
- **Wrong filters**: counting returned parcels as delivered, mixing periods.
- **Causal overreach**: "X caused Y" from a correlation.
- **Silent assumptions**: treating blanks as zeros, dropping rows.

**Verify**: recompute each number yourself (SQL, pandas, spreadsheet); read any code the AI wrote before running it; ask it to show its method; never paste personal or confidential data into tools that are not approved (AI for Everyone, GRC G9).

**Interactive:** Claim, recompute, verdict. The AI answered in four seconds. Take four minutes and see how much of it is true.

## Watch it done

Achieng recomputes A5, Lagos's on-time rate: the AI's figure is about nine points too high. A8 claims heavier parcels caused lateness in every office; the correlation is near zero: incorrect.

## Lab

1. Run `lil-check seed da-d10`. Read `DATA/D10/ai-claims.csv`.
2. Recompute each claim from `deliveries.csv`.
3. Write `DATA/D10/claim-checks.csv` (`id,verdict`): `correct` or `incorrect`.
4. Run `lil-check da-d10-m1`.

## Your variation

Ask an approved AI assistant to write pandas code for one KFL question. Read the code: what would you change before running it?

## Check

Answer the questions in this Mission's check.

## Workplace note

AI speeds analysis up only for analysts who check it. That checking skill is now in demand.
