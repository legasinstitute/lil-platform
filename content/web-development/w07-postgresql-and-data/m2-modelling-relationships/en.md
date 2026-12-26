---
id: m2-modelling-relationships
lang: en
title: "Modelling relationships"
minutes: 180
outcomes:
  - "Split data into related tables with foreign keys."
  - "Join tables to answer questions across them."
  - "Normalise to remove duplication and anomalies."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Customers and parcels, done right

Right now a parcel row repeats the customer's name and phone on every parcel — duplicated, and wrong the moment a customer changes their number. Model it properly: a `customers` table and a `parcels` table linked by a **foreign key**, and learn to **join** them. This is data modelling, the skill that separates a database from a spreadsheet.

## Concept

Real data has **relationships**. A customer has many parcels (one-to-many). Model each **entity** as its own table and link them:

```sql
CREATE TABLE customers (
  id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name   text NOT NULL,
  phone  text NOT NULL
);
ALTER TABLE parcels ADD COLUMN customer_id bigint
  REFERENCES customers(id) ON DELETE RESTRICT;
```

A **foreign key** (`customer_id REFERENCES customers(id)`) says every parcel's customer must exist — the database enforces it. **Join** to read across tables:

```sql
SELECT p.id, p.status, c.name, c.phone
FROM parcels p
JOIN customers c ON c.id = p.customer_id
WHERE c.phone = '+23276...';
```

**Normalisation** means storing each fact once: the customer's phone lives in `customers`, not copied onto every parcel. Change it in one place and every join sees the new value. (Three normal forms are the usual goal; the practical rule is "don't repeat a fact".)

## Watch it done

Kojo creates `customers`, adds `customer_id` to `parcels` as a foreign key, and moves the names/phones into `customers`. He tries to insert a parcel with a `customer_id` that does not exist — the foreign key rejects it. He joins to list each parcel with its customer's name, and updates one customer's phone once; every joined result shows the new number. No duplication, no drift.

## Lab

1. Create a `customers` table (identity primary key, name, phone).
2. Add a `customer_id` foreign key to `parcels` referencing it. Migrate your sample data so each parcel points to a customer.
3. Write joins: every parcel with its customer's name and phone; all parcels for a given phone number; a count of parcels per customer.
4. Prove the foreign key rejects an orphan parcel; change one customer's phone and show the joins reflect it. Save as `model.sql`. Commit.

## Your variation

Add a `cities` table and make `parcels.city` a foreign key to it, so the set of valid cities is enforced by the database. Join it in to list the city name.

## Workplace note

Foreign keys and joins are the heart of relational data. A developer who models entities and relationships — rather than one wide table of repeated values — builds systems that stay correct as data changes, which is most of what "good database design" means in practice.
