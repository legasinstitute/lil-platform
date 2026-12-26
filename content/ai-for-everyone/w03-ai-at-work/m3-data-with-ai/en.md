---
id: m3-data-with-ai
lang: en
title: "Data with AI"
minutes: 180
outcomes:
  - "Use AI to suggest analysis, then check every number yourself."
  - "Recompute figures with spreadsheet formulas."
  - "Record your method so others can repeat it."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** March numbers for the managers' meeting

An AI tool read our March deliveries file and gave five numbers. Some managers will make decisions on these. Recompute every one in a spreadsheet and tell me which the AI got right.

## Concept

AI tools can help with data: suggesting what to look at, writing formulas, explaining results. But they can **miscount, misread columns or invent figures**, especially in long files.

**Rule**: any number that will be used for a decision is **recomputed** by a person with a method others can repeat.

**Spreadsheet tools for checking**
- `SUM` and `SUMIF` for totals; `COUNTIF` and `COUNTIFS` for counts with conditions; `AVERAGEIF` for averages by group.
- A **pivot table** (Data > Pivot Table in LibreOffice Calc) to count or sum by route.
- Filters to look at the rows behind a number.

**Late deliveries** at KFL: Freetown city over 24 hours, up-country over 72 hours (from the facts sheet). For a two-part rule like this, add a helper column: `=IF(OR(AND(C2="Freetown city";F2>24);AND(C2<>"Freetown city";F2>72));1;0)` and sum it. (LibreOffice uses `;` between arguments in many regions; Excel and some settings use `,`.)

**Interactive:** Check the number. The AI looked at KFL's deliveries and says that the busiest route was Bo. Prove it or correct it.

## Watch it done

The AI says "The busiest route was Bo." Fatmata makes a pivot table: count of id by route. Freetown city has the most deliveries. The AI was wrong. For the Bo average she uses `=AVERAGEIF(C:C;"Bo";F:F)` and gets 67.4 hours: the AI was right on that one.

## Lab

1. Open `AI/W03/deliveries.csv` (400 rows) in LibreOffice Calc and `AI/W03/ai-data-claims.md`.
2. Recompute the five figures. Write `AI/W03/data-check.csv` with columns `question,ai_value,correct_value,ai_was_right`, rows in the same order (1 to 5). Give the busiest route by name; numbers without currency symbols.
3. Record the formulas or pivot tables you used in `AI/W03/data-method.md`.
4. Run `lil-check ai-w03-m3`.

## Your variation

Ask an AI assistant to write the formula for "late deliveries". Test its formula on your sheet. Did it match your number?

## Check

Answer the questions in this Mission's check.

## Workplace note

Managers trust people whose numbers are always right and whose methods can be repeated. Checking AI figures is a quick way to earn that trust.
