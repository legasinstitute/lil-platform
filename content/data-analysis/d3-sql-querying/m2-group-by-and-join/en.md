---
id: m2-group-by-and-join
lang: en
title: "GROUP BY and JOIN"
minutes: 210
outcomes:
  - "Aggregate with GROUP BY and filter groups with HAVING."
  - "Combine tables with JOIN."
  - "Avoid common join mistakes."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** By office, by driver, by segment

Now the managers want breakdowns. Answer q06 to q10.

## Concept

**GROUP BY** makes one result row per group:
```sql
SELECT office, COUNT(*) AS deliveries, ROUND(AVG(fee_usd), 2) AS avg_fee
FROM deliveries
GROUP BY office
ORDER BY office;
```
**HAVING** filters groups after aggregation (WHERE filters rows before). A neat trick: `AVG(actual_hours > promised_hours)` is the share of late parcels, because a true comparison is 1.

**JOIN** combines tables on a key:
```sql
SELECT d.name, COUNT(*) AS n
FROM deliveries x
JOIN drivers d ON d.driver_id = x.driver_id
GROUP BY d.driver_id
ORDER BY n DESC;
```
`JOIN` keeps only matches; `LEFT JOIN` keeps all rows from the left table. Joining on the wrong key, or a key that is not unique, multiplies rows: always check counts before and after.

**Interactive:** JOIN, and a count that must not change. Who delivered the most? The names are in one table and the deliveries in another.

## Watch it done

Achieng checks her join: 3,000 deliveries before, 3,000 rows after joining to drivers: no duplication.

## Lab

1. Write `q06.sql` to `q10.sql` in `DATA/D3/` for tasks q06 to q10.
2. Run `lil-check da-d3-m2`.

## Your variation

Write a query for on-time rate by office and route together. What do you notice?

## Check

Answer the questions in this Mission's check.

## Workplace note

Aggregations and joins turn raw records into management numbers.
