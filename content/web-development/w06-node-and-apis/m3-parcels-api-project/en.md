---
id: m3-parcels-api-project
lang: en
title: "Project: the parcels API"
minutes: 240
outcomes:
  - "Structure an Express app into routes, logic and data layers."
  - "Connect the React front-end to your own API with CORS."
  - "Ship a running front-end + back-end."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Wire the real front-end to a real back-end

Turn your API into a tidy service and connect the React portal to it instead of the static JSON file. Structure the code so it is ready for a database next week, enable the browser to call it (CORS), and run both together. This is your first **full-stack** project: your front-end talking to your back-end.

## Concept

**Structure** an Express app so each part has one job:

- `routes/parcels.js` — the HTTP routes (request in, response out).
- `data/store.js` — where parcels live (an array now; a database next week). Routes call the store, never touch storage directly.
- `app.js` — wires middleware and routes; `server.js` — starts it.

This separation means swapping the array for PostgreSQL next week touches only `store.js`.

**CORS**: browsers block a page on one origin (`localhost:5173`) from calling an API on another (`localhost:3000`) unless the API allows it. Enable it in development:

```bash
npm install cors
```
```js
app.use(cors({ origin: "http://localhost:5173" }));
```

In the React app, point `fetch` at `http://localhost:3000/parcels` instead of the static file. Run both dev servers at once.

## Watch it done

Kojo refactors into `routes/`, `data/store.js` and `app.js`. He adds `cors` for the Vite origin. In React he replaces the static fetch URL with the API URL; the track search and parcel list now come from his Express server. He creates a parcel via `POST` in the REST client and it appears in the React list on refresh. Two servers, one app.

## Lab

1. Refactor your API into `app.js`, `routes/parcels.js` and `data/store.js` (all storage access behind the store).
2. Add and configure `cors` for your Vite origin.
3. Point the React app's fetches at the API. Run both servers; confirm the portal lists and searches live data from your server.
4. Add a short README: how to run the back-end and front-end together. Commit both (one repo or two, your choice — say which in the README).

## Your variation

Add request logging middleware that prints method, path and status for every request (a tiny `app.use` that logs), so you can see the front-end's calls hitting the API.

## Workplace note

"Front-end calls back-end, structured so storage can change without touching routes" is the shape of almost every web product. Being able to stand both up locally, get past CORS, and see data flow end to end is the moment you become a full-stack developer.
