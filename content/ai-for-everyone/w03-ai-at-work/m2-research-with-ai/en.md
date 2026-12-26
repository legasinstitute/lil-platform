---
id: m2-research-with-ai
lang: en
title: "Research with AI"
minutes: 150
outcomes:
  - "Check that sources cited by an AI exist and say what is claimed."
  - "Spot misquoted and invented citations."
  - "Write research notes with real references."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** Board briefing facts

I asked an AI to pull facts from our 2026 reports for a board briefing. It gave me eight statements with references. Before anything goes to the board, check every reference in our library.

## Concept

AI tools can produce **citations that look real but are not**: the document does not exist, the page says something different, or the number was changed. Even tools that search the web can misread a source.

**Check every citation**
1. Does the cited document exist? (In your library, the web, the database.)
2. Is the cited page or section there?
3. Does it say what the AI claims, with the same numbers and meaning?

**Verdicts**: **supported**, **misquoted** (exists but says something different), **does not exist**.

**Write research notes properly**: quote or paraphrase the source, give the exact reference, and never cite something you have not opened.

**Interactive:** Open the source. An AI wrote a briefing with neat references. Open every one, because some of them do not exist.

## Watch it done

Statement 2: "Truck fuel use averaged 25 litres per 100 km [L1, page 5]". Fatmata opens L1, page 5: 31 litres. Misquoted. Statement 7 cites "L5-staff-survey-2026". There is no L5 in the library. Does not exist. She removes it from the briefing rather than looking for something that says the same.

## Lab

1. Open `AI/W03/ai-research-answer.md` and the folder `AI/W03/library/`.
2. Write `AI/W03/citations-checked.csv` with columns `n,verdict,evidence` (verdict: `supported`, `misquoted`, `does_not_exist`; evidence: what the document really says, or "not in library").
3. Run `lil-check ai-w03-m2`.

## Your variation

Ask a web-connected AI assistant a question about a topic you know well and ask for sources. Open three of them. How many support the claims exactly?

## Check

Answer the questions in this Mission's check.

## Workplace note

A single invented citation in a board paper, a grant application or a court document can damage trust badly. Checking sources is a basic professional duty.
