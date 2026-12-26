---
id: m1-relationships
lang: en
title: "Relationships"
minutes: 150
outcomes:
  - "Identify entities and relationships."
  - "Recognise one-to-one, one-to-many and many-to-many."
  - "Know how each is stored."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** How do things relate?

Before we design tables we need to agree how things relate. Classify the six statements in `relationships.csv`.

## Concept

**Entities** are things we store data about (customers, orders, drivers). **Relationships** connect them:
- **one_to_one**: each A has one B and each B one A (driver and staff ID card). Often a single table, or two tables sharing a key.
- **one_to_many**: one A has many B; each B has one A (customer and orders). Stored with a **foreign key** in the "many" table (orders.customer_id).
- **many_to_many**: many A to many B (orders and products). Needs a **junction table** (order_items) with two foreign keys.

**Interactive:** Three relationships. One driver, one ID card. One customer, many orders. Many orders, many products.

## Watch it done

Achieng reads E2: an order has many products, a product appears in many orders: many_to_many, so a junction table order_items.

## Lab

1. Run `lil-check seed da-d4` and read `DATA/D4/relationships.csv`.
2. Write `DATA/D4/cardinality.csv` (`id,cardinality`): `one_to_one`, `one_to_many`, `many_to_many`.
3. Run `lil-check da-d4-m1`.

## Your variation

Name the entities and relationships in a system you use (school, church, shop).

## Check

Answer the questions in this Mission's check.

## Workplace note

Modelling relationships is the first step in building any database or data warehouse.
