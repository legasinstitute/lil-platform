---
id: m3-business-questions
lang: en
title: "Answering business questions with data"
minutes: 180
outcomes:
  - "Turn a vague business question into precise, testable queries."
  - "Automate a query-based report in Python with parameters."
  - "Present findings with numbers, caveats and a recommendation."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mariama Kamara (copied: Kwame Mensah)
**Subject:** Are we losing money on small customers?

The owners think small customers cost more than they bring in. Some say we should drop everyone with fewer than five shipments a month. Before Friday's meeting I need facts: who are the small customers, how much they bring in, how fast they pay, and what we would lose. One page, with numbers.

## Concept

**From question to queries**

1. **Define terms precisely.** "Small customer" = fewer than 5 shipments per month on average over the last 3 months? Write the definition down and get it agreed.
2. **Break the question into measurable parts:** count of small customers; their share of revenue; average fee; average days to pay; unpaid balance.
3. **Write and check each query.** Sanity-check totals against known numbers (total revenue should equal last month's figure in accounts).
4. **Look for traps:** new customers who joined last month look small; one-off large shipments distort averages (use medians as well); missing payments may be data errors.
5. **Present**: the answer first, then the evidence, the caveats, and a recommendation.

**Automating the report** in Python:

```python
import sqlite3
con = sqlite3.connect("kfl.db")
rows = con.execute(
    "SELECT ... WHERE shipped_on BETWEEN ? AND ?", (start, end)).fetchall()
```

Parameters for dates make the same report reusable every month.

**Medians in SQL** are awkward in SQLite; compute them in Python with `statistics.median`, or use DuckDB which has `median()`.

**Visual:** the step-through "From question to answer" takes Mariama's question through definitions, five queries, a sanity check and the final one-page summary.

## Watch it done

Kwame and Mariama agree the definition, then Kwame writes five queries and a Python script `small_customers.py --from 2027-02-01 --to 2027-04-30`. Result: 15 small customers bring 18.7% of revenue; Kwame then compares how fast each group pays and how their volumes are changing. Recommendation: keep them; offer a prepaid bundle; review again in three months. One page, with a small table and the definitions at the bottom.

## Lab

1. Use the definition agreed for KFL: a **small customer** is one of the quarter of customers with shipments in the date range (rounded down) that brought in the least revenue in that range (ties broken by customer ID). Write `CC/W08/small_customers.py` that takes `--db`, `--from` and `--to` and prints, as its first two lines, `small customers: N` and `revenue share: X%` (one decimal), then: the definition used, number of small customers, their revenue and share, median and mean fee, median days to pay, unpaid balance, compared with other customers.
2. Use parameters for all values in SQL.
3. Write the one-page brief `CC/W08/small-customers-brief.md` for Mariama: answer first, a table, two caveats, a recommendation.
4. Run `lil-check cc-w08-m3`. It runs your script for two date ranges and checks the numbers.

## Your variation

One owner says: "The average fee proves small customers are unprofitable." What extra information would you need to say anything about profit, not just revenue?

## Check

Answer the questions in this Mission's check.

## Workplace note

Decisions are only as good as the definitions and data behind them. Analysts who state definitions, sanity-check totals and name caveats are trusted; those who give one impressive number without context are not, for long.
