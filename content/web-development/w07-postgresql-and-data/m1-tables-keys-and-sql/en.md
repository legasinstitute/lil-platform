---
id: m1-tables-keys-and-sql
lang: en
title: "Tables, keys and SQL"
minutes: 180
outcomes:
  - "Create tables with types, primary keys and constraints."
  - "Insert, query, update and delete rows with SQL."
  - "Run SQL against PostgreSQL with psql."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Real storage — PostgreSQL

An in-memory array forgets everything when the server restarts. The portal needs a real database. We use **PostgreSQL**. Create the `parcels` table properly — right types, a primary key, sensible constraints — and learn to query it with SQL. You met SQL in Computing Core; now you own the schema.

## Concept

A **relational database** stores data in **tables** of typed **columns** and **rows**. Create one with a clear schema:

```sql
CREATE TABLE parcels (
  id          text PRIMARY KEY,
  city        text NOT NULL,
  weight_kg   numeric NOT NULL CHECK (weight_kg >= 0),
  urgent      boolean NOT NULL DEFAULT false,
  status      text NOT NULL DEFAULT 'received',
  created_at  timestamptz NOT NULL DEFAULT now()
);
```

- **Primary key** (`id`): unique, identifies each row.
- **Types** (`text`, `numeric`, `boolean`, `timestamptz`): the database enforces them.
- **Constraints** (`NOT NULL`, `CHECK`, `DEFAULT`): the database refuses bad data — a safety net your app code cannot forget.

**CRUD** in SQL:

```sql
INSERT INTO parcels (id, city, weight_kg) VALUES ('KFL-1', 'Bo', 8);
SELECT * FROM parcels WHERE city = 'Bo' ORDER BY created_at DESC;
UPDATE parcels SET status = 'delivered' WHERE id = 'KFL-1';
DELETE FROM parcels WHERE id = 'KFL-1';
```

Run these with **`psql`** (the PostgreSQL client you installed), connected to a `kfl_portal` database you create.

## Watch it done

Kojo creates the database (`createdb kfl_portal`), connects (`psql kfl_portal`), and runs the `CREATE TABLE`. He inserts three parcels, then tries `INSERT ... weight_kg -5` — the `CHECK` rejects it. He selects Bo parcels ordered by date, updates one to delivered, and deletes a test row. The database enforces his rules whether or not the app remembers to.

## Lab

1. Create a `kfl_portal` database and connect with `psql`.
2. Create the `parcels` table with a primary key, correct types and at least one `CHECK` and one `DEFAULT`.
3. Insert five parcels. Run queries: all Bo parcels; parcels over 5kg; the five most recent. Update a status; delete a test row.
4. Try one deliberately bad insert and confirm the constraint rejects it.
5. Save your SQL as `schema.sql` and `queries.sql` and commit them.

## Your variation

Add a `CHECK` that `status` must be one of a fixed set (`'received','in_transit','delivered'`), and confirm an invalid status is rejected.

## Workplace note

The schema is the foundation of an app's correctness. A developer who picks the right types, sets a primary key, and lets the database enforce constraints prevents whole categories of bugs that application code alone never catches.
