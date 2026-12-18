---
id: m1-tables-and-keys
lang: en
title: "Tables and keys"
minutes: 150
outcomes:
  - "Explain tables, rows, columns, primary keys and foreign keys."
  - "Design a small relational schema without repeated data."
  - "Create tables and load data in SQLite."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** One spreadsheet, five copies of every customer

KFL's shipments live in one giant spreadsheet where every row repeats the customer's name, phone and address. When Sierra Cement changed address, it was updated in 40 rows and missed in 300. We are moving to a proper database. Design the tables first.

## Concept

A **relational database** stores data in **tables**: each **row** is one thing (a customer, a shipment), each **column** one attribute with a type.

- A **primary key** uniquely identifies each row: `customer_id`.
- A **foreign key** in one table points to a primary key in another: `shipments.customer_id → customers.customer_id`. The database can enforce that it exists.
- **Normalisation:** store each fact once. Customer details live in `customers`; shipments refer to the customer by ID. Change the address once; every shipment sees it.

**KFL schema**

```
customers(customer_id PK, name, city, phone)
routes(route_id PK, name, distance_km)
shipments(shipment_id PK, customer_id FK, route_id FK, shipped_on DATE, weight_kg, fee, status)
payments(payment_id PK, shipment_id FK, paid_on DATE, amount)
```

**SQLite** is a complete SQL database in a single file, built into Python (`import sqlite3`) and available as the `sqlite3` command. **DuckDB** is similar and fast for analysis. Large systems use PostgreSQL, MySQL or SQL Server; the SQL you learn transfers.

```sql
CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT,
  phone TEXT
);
CREATE TABLE shipments (
  shipment_id TEXT PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
  route_id INTEGER NOT NULL REFERENCES routes(route_id),
  shipped_on DATE NOT NULL,
  weight_kg REAL CHECK (weight_kg > 0),
  fee INTEGER,
  status TEXT
);
PRAGMA foreign_keys = ON;   -- SQLite enforces foreign keys only when this is on
```

**Visual:** the linked view "From spreadsheet to tables" shows the repeated-data spreadsheet on one side; click "normalise" to split it into tables with keys and arrows.

## Watch it done

Kwame creates `kfl.db`, the four tables with constraints, turns foreign keys on, loads `customers.csv` and `routes.csv` with Python's `csv` and `executemany`, then tries to insert a shipment for customer 999. SQLite refuses: `FOREIGN KEY constraint failed`. The database now protects the data.

## Lab

1. Run `lil-check seed cc-w08`. It creates `CC/W08/flat-shipments.csv` (the messy one-sheet version) and `kfl.db` with no tables yet.
2. Draw your schema (text or a diagram) in `CC/W08/schema.md`, with keys and why.
3. Write `create.sql` with the four tables, primary keys, foreign keys and at least two CHECK constraints. Apply it to `kfl.db`.
4. Write `load.py` that splits the flat CSV into the tables, without duplicating customers, and reports counts.
5. Run `lil-check cc-w08-m1`. It inspects the schema and data in `kfl.db`.

## Your variation

Explain to Hawa in four sentences why the database refused a shipment for customer 999, and why that is good.

## Check

Answer the questions in this Mission's check.

## Workplace note

Almost every business system (ERP, CRM, logistics, banking, the LIL platform itself) stores its data in relational databases. Schema design mistakes are expensive to fix later; constraints catch bad data at the door instead of in next year's audit.
