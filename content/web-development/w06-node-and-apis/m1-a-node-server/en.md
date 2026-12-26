---
id: m1-a-node-server
lang: en
title: "A Node server from scratch"
minutes: 180
outcomes:
  - "Explain the request/response cycle and HTTP methods and status codes."
  - "Run a minimal HTTP server in Node."
  - "Return JSON and set status codes correctly."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Our own server

So far the front-end reads a static JSON file. Real portals talk to a **server** that can look things up, check permissions and change data. Build your first server in Node that answers requests over HTTP and returns parcel data as JSON. Understand what is actually happening on the wire first — it makes everything after this easier.

## Concept

The web is **request → response**. A client (browser) sends an HTTP **request**: a **method** (`GET` read, `POST` create, `PUT`/`PATCH` update, `DELETE` remove), a **path** (`/parcels/KFL-1`), headers, and sometimes a body. The server sends a **response**: a **status code** and usually a body.

Status codes you must know: **200** OK, **201** Created, **400** Bad Request, **401** Unauthorized, **403** Forbidden, **404** Not Found, **500** Server Error. (You met these in Computing Core; now you *send* them.)

A minimal Node server:

```js
import { createServer } from "node:http";
const server = createServer((req, res) => {
  if (req.method === "GET" && req.url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ ok: true }));
  } else {
    res.writeHead(404, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "not found" }));
  }
});
server.listen(3000, () => console.log("listening on http://localhost:3000"));
```

Test it with the browser, `curl http://localhost:3000/health`, or the REST client in your editor.

## Watch it done

Kojo writes the server above, runs `node server.js`, and visits `/health` → `{"ok":true}` with 200. He asks for `/nope` → `{"error":"not found"}` with 404. He adds a `GET /parcels` branch that returns his parcel array as JSON with the right `Content-Type`. `curl -i` shows the status line and headers he set — he is now speaking HTTP, not guessing.

## Lab

1. Create a Node project (`npm init -y`, set `"type":"module"`), and `server.js`.
2. Handle `GET /health` (200, `{ok:true}`) and `GET /parcels` (200, your parcel array as JSON).
3. Everything else → 404 JSON. Set `Content-Type: application/json` on every response.
4. Test each route with `curl -i` (note the status codes) and in the browser. Commit.

## Your variation

Add `GET /parcels/:nothing-yet` handling by reading `req.url`: if the path is `/parcels/` plus an id, find that parcel and return it (200) or 404 if unknown. (Routing gets much nicer with Express next module.)

## Workplace note

Understanding request/response and status codes at the raw level — before a framework hides them — is what lets you debug any API, read any network tab, and design endpoints that behave correctly. It is a permanent advantage.
