---
id: m1-api-service
lang: en
title: "Serve the assistant as an API"
minutes: 150
outcomes:
  - "Build a FastAPI service around the assistant."
  - "Stream responses."
  - "Handle errors and timeouts."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Put the assistant behind an API

A script isn't a product. Wrap your assistant in a FastAPI service with a clean endpoint, streaming responses, request validation, and sane error handling, so other systems (a web chat, the support tool) can call it.

## Concept

Productionising starts with a stable interface. **FastAPI** gives you a typed HTTP endpoint: validate the request (Pydantic), call the assistant, return the answer — ideally **streamed** token-by-token so the user sees output immediately instead of waiting for the whole reply. You handle the realities: model timeouts, upstream errors (return a clean 5xx, never a stack trace), and request validation (reject malformed input early). This is the boundary between your AI logic and the rest of the world, so it must be robust and well-defined.

## Watch it done

Fatima writes a `/chat` endpoint: validated request in, streamed answer out. She adds a timeout so a stuck model returns a clean error, and makes malformed requests fail with a clear 422. She calls it from curl and from a tiny web page — the answer streams in. 'Now it's something other systems can rely on,' she says.

## Lab

1. Build a FastAPI service exposing your assistant via a validated endpoint.
2. Stream the response so output appears progressively.
3. Handle timeouts and upstream errors with clean HTTP responses (no stack traces to clients).
4. Test with curl and a minimal client; commit the service.

## Your variation

Add a `/health` endpoint and request/response logging (without logging secrets or full PII) — the basics any service needs.

## Workplace note

A robust, well-defined API is what turns your assistant from a demo into infrastructure other teams can build on. The interface is a contract; make it reliable.
