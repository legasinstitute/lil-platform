---
id: m1-select-where-and-order
lang: en
title: "SELECT, WHERE and ORDER BY"
minutes: 180
outcomes:
  - "Read tables with SELECT."
  - "Filter with WHERE and sort with ORDER BY."
  - "Count, sum and limit results."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Questions for the database

Our delivery data now lives in a SQLite database. Answer the first five questions in `tasks.md` with SQL.

## Concept

**SQLite** is a small, free database in a single file (`kfl.db`). Open it with **DB Browser for SQLite** (Execute SQL tab) or the `sqlite3` command line: `sqlite3 kfl.db`, then `.tables` and `.schema deliveries`. Save each query in its own `.sql` file: the Lab Kit runs your files against a fresh copy of the data.

**Basics**
```sql
SELECT delivery_id, office, fee_usd      -- columns
FROM deliveries                          -- table
WHERE office = 'Lagos' AND status = 'delivered'   -- filter rows
ORDER BY fee_usd DESC, delivery_id       -- sort
LIMIT 5;                                 -- first rows only
```
- Text in single quotes; dates as text `'2027-03-01'` compare correctly in ISO format: `WHERE date BETWEEN '2027-03-01' AND '2027-03-31'`.
- `COUNT(*)`, `SUM(fee_usd)`, `AVG(...)`, `ROUND(x, 2)`.
- `IS NULL` for missing values (never `= NULL`).

**Interactive:** Anatomy of a query. The five highest fees in Lagos. Five lines, and the database does not read them in the order you wrote them.

## Watch it done

Achieng writes q03: `SELECT COUNT(*) FROM deliveries WHERE status = 'returned';` and saves it as `q03.sql`.

## Lab

1. Run `lil-check seed da-d3`. Open `DATA/D3/kfl.db` in DB Browser for SQLite or `sqlite3`.
2. Write `q01.sql` to `q05.sql` in `DATA/D3/` for tasks q01 to q05 in `tasks.md`.
3. Run `lil-check da-d3-m1`.

## Your variation

Write one extra query of your own and explain what it tells a manager.

## Check

Answer the questions in this Mission's check.

## Workplace note

SQL is the most requested skill in data analyst job adverts.
