---
id: m2-rest-api-with-express
lang: en
title: "A REST API with Express"
minutes: 180
outcomes:
  - "Build routes with Express and read params and JSON bodies."
  - "Design RESTful endpoints for a resource."
  - "Validate input and return correct status codes."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** A proper parcels API

Hand-parsing `req.url` does not scale. Use **Express**, the standard Node web framework, to build a clean **REST API** for parcels: list them, get one, create one, update its status. Validate what comes in and return the right status codes. The React front-end will call this.

## Concept

**REST** maps HTTP methods onto a resource (`parcels`):

| Method & path | Does |
|---|---|
| `GET /parcels` | list all |
| `GET /parcels/:id` | get one |
| `POST /parcels` | create (body = new parcel) → 201 |
| `PATCH /parcels/:id` | update fields → 200, or 404 |
| `DELETE /parcels/:id` | remove → 204, or 404 |

**Express**:

```js
import express from "express";
const app = express();
app.use(express.json());                 // parse JSON request bodies

app.get("/parcels", (req, res) => res.json(parcels));
app.get("/parcels/:id", (req, res) => {
  const p = parcels.find(x => x.id === req.params.id);
  return p ? res.json(p) : res.status(404).json({ error: "not found" });
});
app.post("/parcels", (req, res) => {
  const { id, city, kg } = req.body;
  if (!id || !city) return res.status(400).json({ error: "id and city required" });
  parcels.push({ id, city, kg: Number(kg) || 0, status: "received" });
  res.status(201).json(parcels.at(-1));
});
app.listen(3000);
```

`:id` is a **route param** (`req.params.id`); the JSON body is `req.body` after `express.json()`. **Validate** every write and return **400** for bad input. (Data is in-memory for now; the database comes next week.)

## Watch it done

Kojo builds the five routes. `GET /parcels` lists; `GET /parcels/KFL-1` returns one or 404; `POST /parcels` with a good body returns 201 and the new parcel, with a missing field returns 400; `PATCH /parcels/KFL-1` with `{"status":"delivered"}` updates and returns it. He tests each with the editor's REST client, watching status codes. Clean, predictable, RESTful.

## Lab

1. `npm install express`. Build an Express API with the five routes above over your in-memory parcel array.
2. Validate `POST` and `PATCH` bodies; return 400 for bad input, 404 for unknown ids, 201 for create, 204 for delete.
3. Test every route and every error case with curl or a REST client. Write the request examples in your README.
4. Commit.

## Your variation

Add `GET /parcels?city=Bo` support: if a `city` query parameter is present, return only parcels for that city. (Read `req.query.city`.)

## Workplace note

Designing resource-shaped endpoints, validating input, and returning honest status codes is the core of back-end work. An API that is predictable and says 400/404/201 correctly is one other developers (and your own front-end) can build on without surprises.
