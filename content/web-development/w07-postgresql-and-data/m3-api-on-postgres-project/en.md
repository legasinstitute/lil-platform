---
id: m3-api-on-postgres-project
lang: en
title: "Project: the API on a real database"
minutes: 240
outcomes:
  - "Connect a Node API to PostgreSQL with a pooled client."
  - "Use parameterised queries to prevent SQL injection."
  - "Ship a persistent full-stack portal."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Make the portal remember

Swap the API's in-memory array for PostgreSQL so the portal keeps data across restarts. Because you hid storage behind `store.js` in week 6, this changes almost nothing else. Use **parameterised queries** — never string-building — so you are safe from SQL injection from day one. This makes the portal a real, persistent product.

## Concept

Connect Node to PostgreSQL with the `pg` driver and a connection **pool**:

```bash
npm install pg
```
```js
import pg from "pg";
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
export async function getParcel(id) {
  const { rows } = await pool.query("SELECT * FROM parcels WHERE id = $1", [id]);
  return rows[0] ?? null;
}
export async function createParcel(p) {
  const { rows } = await pool.query(
    "INSERT INTO parcels (id, city, weight_kg) VALUES ($1,$2,$3) RETURNING *",
    [p.id, p.city, p.kg]);
  return rows[0];
}
```

**Parameterised queries** (`$1, $2` with a values array) are non-negotiable: they send data separately from the SQL, so a value like `'; DROP TABLE parcels; --` is treated as text, not code. Building SQL by string concatenation is the classic **SQL injection** hole (you will study the attack in week 8). Keep the connection string in an **environment variable** (`DATABASE_URL`), never hard-coded (use a `.env` file that is git-ignored; document it as `CHANGE_ME` in `.env.example`).

## Watch it done

Kojo rewrites `store.js` to use `pg` with parameterised queries for list/get/create/update/delete — the route files do not change at all. He sets `DATABASE_URL` in a git-ignored `.env`, starts the API, and the React portal now reads and writes the database. He restarts the server; the parcels are still there. He tries a malicious id through the search — it is treated as a harmless string, no injection.

## Lab

1. `npm install pg`. Rewrite `data/store.js` to query PostgreSQL with **parameterised** queries for all five operations. Routes stay unchanged.
2. Read `DATABASE_URL` from the environment; add `.env` (git-ignored) and a committed `.env.example` with `DATABASE_URL=CHANGE_ME`.
3. Run API + database + React together. Create, list, search, update and delete parcels through the portal; restart the server and confirm data persists.
4. Commit. In the README, document the env var and how to set up the database.

## Your variation

Add pagination to `GET /parcels` with `LIMIT` and `OFFSET` from query params (`?limit=20&offset=0`), so the list does not return thousands of rows at once.

## Workplace note

A front-end, an API and a database — persistent, with parameterised queries and secrets in the environment — is a complete, professional web application. "I built a full-stack portal on PostgreSQL and it's safe from injection" is a sentence that gets juniors hired.
