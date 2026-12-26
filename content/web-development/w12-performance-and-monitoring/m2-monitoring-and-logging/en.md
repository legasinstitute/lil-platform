---
id: m2-monitoring-and-logging
lang: en
title: "Monitoring, logging and errors"
minutes: 180
outcomes:
  - "Add structured logging and a health endpoint."
  - "Capture and triage runtime errors."
  - "Know when the app is down before customers tell you."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Know it broke before a customer calls

Once the portal is live, you are responsible for keeping it up. Add the three things every running service needs: **structured logs** you can search, **error capture** so crashes come to you with a stack trace, and a **health check** plus uptime monitoring so you learn about an outage from a tool, not an angry customer.

## Concept

**Structured logging**: log JSON lines (not random `console.log`) with a level, a message and useful fields (request id, user id, path, status, duration). JSON logs are searchable and aggregatable:

```js
log.info({ reqId, userId, path: req.path, status, ms }, "request");
```

Log every request (method, path, status, duration) and every error. **Never log secrets or passwords.**

**Error capture**: wrap the app in an error handler that logs the full error server-side and returns a generic message to the client; send errors to an error-tracking service (e.g. Sentry's free tier) so you get the stack trace, the release, and how often it happens — instead of hunting through logs.

**Health & uptime**: expose `GET /health` (and a deeper `/ready` that checks the database). Point an **uptime monitor** (many free ones) at `/health`; it alerts you when the app stops responding. Watch a few **key metrics**: error rate, request latency, and that the database is reachable.

## Watch it done

Kojo swaps `console.log` for a structured logger (pino), logs each request with duration and status, and adds an error-handling middleware that logs the stack and returns `{error:"server error"}`. He wires Sentry (free tier) so an unhandled error shows up with its stack and a count. He adds `/ready` (checks the DB) and points a free uptime monitor at it. He kills the database; `/ready` goes 503, the monitor alerts, and the logs show exactly why.

## Lab

1. Add a structured logger; log each request (method, path, status, duration) and each error as JSON. Confirm no secrets are logged.
2. Add an error-handling middleware that logs the full error and returns a safe generic message. (Optionally wire a free error-tracking service.)
3. Add `/health` and a `/ready` that checks the database; return 503 when the DB is down.
4. Point a free uptime monitor at `/health` (or describe how). Simulate a failure (stop the DB) and show the logs and the `/ready` 503. Commit.

## Your variation

Add a request id: generate one per request, attach it to every log line for that request, and return it in an `X-Request-Id` header so a customer's error report can be traced to its exact logs.

## Workplace note

Running software is half the job. A service with structured logs, error tracking, a real health check and uptime alerting is one a team can operate calmly. A junior who adds these — and who never logs a secret — is trusted to put things in production.
