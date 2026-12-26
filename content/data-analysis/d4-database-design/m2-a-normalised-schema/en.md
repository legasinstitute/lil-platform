---
id: m2-a-normalised-schema
lang: en
title: "A normalised schema"
minutes: 210
outcomes:
  - "Explain redundancy and update anomalies."
  - "Normalise a flat table into related tables."
  - "Write CREATE TABLE with primary and foreign keys."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** One big sheet is hurting us

Sales keeps orders in one flat sheet (`orders-flat.csv`): customer names repeated on every line, product names too. Design a proper schema.

## Concept

**Problems with flat tables**: repeated data (redundancy), and **anomalies**: change a customer's city in one row and the others disagree (update anomaly); you cannot add a product until someone orders it (insert anomaly); deleting the last order loses the customer (delete anomaly).

**Normalisation** (in practice, to **third normal form**): each table is about one thing; each non-key column depends on the key, the whole key and nothing but the key.

For the flat orders: **customers**(customer_id PK, name, city), **products**(product_id PK, name, unit_price), **orders**(order_id PK, order_date, customer_id FK), **order_items**(order_id FK, product_id FK, quantity, PK on both).

```sql
CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  order_date TEXT NOT NULL,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id));
```
In SQLite turn on enforcement with `PRAGMA foreign_keys = ON;`.

**Interactive:** From flat to normalised. Mrs Koroma moves house. In the flat table you must find her in seven places.

## Watch it done

Achieng moves customer_name and customer_city to customers, product_name and unit_price to products, and keeps only keys and quantity in order_items.

## Lab

1. Write `DATA/D4/schema.sql` creating `customers`, `products`, `orders` and `order_items` with primary keys and foreign keys.
2. Test it: `sqlite3 test.db < schema.sql` (or DB Browser).
3. Run `lil-check da-d4-m2`.

## Your variation

Write INSERT statements loading the four rows of orders-flat.csv into your schema.

## Check

Answer the questions in this Mission's check.

## Workplace note

Good schemas make reporting reliable for years; bad ones cause endless cleaning.
