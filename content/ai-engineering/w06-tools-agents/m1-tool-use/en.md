---
id: m1-tool-use
lang: en
title: "Tool use: let the model call your functions"
minutes: 150
outcomes:
  - "Define tools/functions for a model."
  - "Parse and execute tool calls safely."
  - "Decide when a tool is needed."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Give the model real abilities

A model can't look up a live order status from text alone. Teach it to call your functions: define a `get_order_status(order_id)` tool, let the model decide when to call it, execute it safely, and feed the result back.

## Concept

**Tool use** (function calling) lets a model request that your code run a function and return the result — turning a text generator into something that can look things up and act. You define tools (name, description, parameters as a schema), the model outputs a structured tool call, **your code validates and executes it**, and you return the result for the model to use in its answer. Critical discipline: the model only *requests*; your code decides whether to run it, validates arguments, and enforces permissions. Never execute a tool call blindly — it's untrusted input.

## Watch it done

Fatima defines `get_order_status(order_id)` with a schema. She asks the assistant 'where is order 8842?' — the model emits a tool call, her code validates the ID, runs the lookup, and returns the status for the model to phrase. For 'delete all orders' there is no such tool, so nothing dangerous can happen. 'The model proposes; your code disposes,' she says.

## Lab

1. Define a tool (e.g. get_order_status) with a clear schema and description.
2. Let the model decide when to call it; parse the structured tool call.
3. Validate arguments and execute safely in your code, then return the result to the model.
4. Test that it calls the tool when needed and answers normally when not; commit it.

## Your variation

Add a second tool (e.g. a shipping-FAQ lookup) and confirm the model picks the right tool for each question.

## Workplace note

Tool use is how LLMs become useful beyond chat — but the safety rule (your code validates and decides) is what keeps a tool-using system from becoming a liability.
