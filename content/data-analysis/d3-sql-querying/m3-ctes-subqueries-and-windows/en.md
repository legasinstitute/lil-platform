---
id: m3-ctes-subqueries-and-windows
lang: en
title: "CTEs, subqueries and windows (module proof)"
minutes: 240
outcomes:
  - "Structure queries with CTEs."
  - "Use subqueries and window functions."
  - "Explain queries to others."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Harder questions

Answer q11 to q14 and write short notes explaining your queries. This is your module proof.

## Concept

**CTE** (common table expression): name a step, then use it.
```sql
WITH monthly AS (
  SELECT substr(date, 1, 7) AS month, SUM(fee_usd) AS revenue
  FROM deliveries GROUP BY month)
SELECT month, ROUND(revenue, 2) FROM monthly ORDER BY month;
```
**Subquery**: a query inside another, for example comparing each customer with the average customer.
**Window functions** compute over related rows without collapsing them: `RANK() OVER (PARTITION BY office ORDER BY COUNT(*) DESC)` ranks drivers within each office. SQLite supports them (version 3.25 and later).
**Anti-join**: `LEFT JOIN ... WHERE x.delivery_id IS NULL` finds customers with no deliveries.

**Notes** sections: Questions answered, Findings (in plain words with numbers), Query explanations (one or two sentences each).

**Interactive:** Window function: the rank starts again. Who is first in each office? GROUP BY gives one row for each office. A window keeps them all.

## Watch it done

Achieng explains q13: "For each office, count deliveries per driver, rank drivers by that count, and keep rank 1."

## Lab: module proof

1. Write `q11.sql` to `q14.sql` in `DATA/D3/`.
2. Write `DATA/D3/sql-notes.md` (200+ words) with sections Questions answered, Findings, Query explanations.
3. Run `lil-check da-d3-m3`, then submit for tutor review.

## Your variation

Rewrite q12 using a CTE instead of a subquery. Which is easier to read?

## Check

Answer the questions in this Mission's check.

## Workplace note

Interviewers for analyst roles often set CTE and window-function tasks.
