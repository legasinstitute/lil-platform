---
id: m2-select-where-join
lang: en
title: "SELECT, WHERE and JOIN"
minutes: 180
outcomes:
  - "Query data with SELECT, WHERE, ORDER BY and LIMIT."
  - "Summarise with GROUP BY, aggregate functions and HAVING."
  - "Combine tables with INNER and LEFT JOIN."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Questions I can finally ask

Now that the data is in tables, Mariama has questions she could never answer from the spreadsheet. Learn to ask the database directly.

## Concept

```sql
SELECT shipment_id, shipped_on, weight_kg
FROM shipments
WHERE status = 'delivered' AND weight_kg > 500
ORDER BY shipped_on DESC
LIMIT 10;
```

- `WHERE` filters rows: `=`, `<>`, `<`, `>`, `BETWEEN '2027-04-01' AND '2027-04-30'`, `IN ('Bo','Kenema')`, `LIKE 'KFL-10%'`, `IS NULL`.
- **Aggregates:** `COUNT(*)`, `SUM(fee)`, `AVG(weight_kg)`, `MIN`, `MAX`.
- **GROUP BY** makes one result row per group; **HAVING** filters groups:

```sql
SELECT route_id, COUNT(*) AS shipments, SUM(fee) AS revenue
FROM shipments
GROUP BY route_id
HAVING COUNT(*) > 100
ORDER BY revenue DESC;
```

**Joins** combine tables through keys:

```sql
SELECT c.name, r.name AS route, s.shipped_on, s.fee
FROM shipments s
JOIN customers c ON c.customer_id = s.customer_id
JOIN routes r    ON r.route_id = s.route_id;
```

- **INNER JOIN** keeps rows that match in both tables.
- **LEFT JOIN** keeps every row from the left table, with NULLs where nothing matches. Use it to find what is *missing*, such as shipments with no payment:

```sql
SELECT s.shipment_id, s.fee
FROM shipments s
LEFT JOIN payments p ON p.shipment_id = s.shipment_id
WHERE p.payment_id IS NULL;
```

**Run queries** in the `sqlite3` shell (`.headers on`, `.mode column`), in DB Browser for SQLite (free), in DuckDB, or from Python with `sqlite3`. From Python, always use **parameters** (`WHERE route_id = ?`), never string formatting: that prevents SQL injection (Week 9).

**Visual:** the linked view "A query and its rows" shows a query beside the tables; edit the WHERE or JOIN and watch which rows light up and which disappear.

## Watch it done

Kwame answers three of Mariama's questions live: shipments per route last month (GROUP BY), the ten largest unpaid shipments (LEFT JOIN + IS NULL + ORDER BY + LIMIT), and customers with no shipments this year (customers LEFT JOIN shipments filtered by date in the ON clause).

## Lab

Answer the 15 questions in `CC/W08/questions.md` (Lab Kit) against `kfl.db`. Save each query in `CC/W08/answers.sql` with a comment naming the question number. Questions range from simple filters to three-table joins and "what is missing" queries.

Then run `lil-check cc-w08-m2`. It runs your queries and compares the results with its own.

## Your variation

Explain, with a two-row example, why a LEFT JOIN with `WHERE p.paid_on > '2027-04-01'` can accidentally behave like an INNER JOIN, and how to fix it.

## Check

Answer the questions in this Mission's check.

## Workplace note

SQL is one of the most requested skills across IT, data, finance and security jobs. Security analysts query log databases, support staff query ticket systems, and analysts query everything. Parameterised queries are mandatory in professional code.
