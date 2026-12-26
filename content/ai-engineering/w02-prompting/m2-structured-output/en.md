---
id: m2-structured-output
lang: en
title: "Structured output: make the model return JSON you can trust"
minutes: 120
outcomes:
  - "Prompt for valid JSON / schema-constrained output."
  - "Validate and repair model output."
  - "Build an extractor that never breaks the pipeline."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Get machine-readable output from a text model

Real systems need structured data, not prose. Build a reliable extractor: given a KFL support email, return clean JSON (category, order_id, sentiment, urgency) that always validates — even when the model misbehaves.

## Concept

Models return text; your code needs structure. The pattern: ask for JSON matching a named schema, give an example, set temperature low, then **validate** the output against the schema (Pydantic) and **repair or retry** on failure — never trust it blindly. Many stacks now offer constrained/JSON mode that guarantees valid JSON; use it when available, but still validate the *fields*. A good extractor degrades safely: on unparseable output it returns a clear error, it does not crash the pipeline or pass garbage downstream.

## Watch it done

Fatima defines a Pydantic model, prompts for JSON with one example, parses the reply, and wraps it in a retry that re-asks once on invalid JSON and raises a clean error after that. She feeds it a messy email with no order number; the extractor returns order_id = null rather than inventing one. Valid, honest, pipeline-safe.

## Lab

1. Define a Pydantic schema for the fields you want to extract from a support email.
2. Prompt the model for JSON matching it (low temperature, one example); use JSON/constrained mode if available.
3. Validate with Pydantic; on failure, retry once then return a clean error.
4. Test on messy and incomplete inputs; confirm it never crashes or invents required fields. Commit.

## Your variation

Add a batch mode that runs the extractor over a CSV of emails and writes a structured CSV/JSONL out, counting how many needed a retry.

## Workplace note

An extractor that always returns valid, validated structure is what lets an LLM sit inside a real data pipeline. Without it, one weird output takes down production.
