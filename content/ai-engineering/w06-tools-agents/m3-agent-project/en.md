---
id: m3-agent-project
lang: en
title: "Project: a tool-using support assistant"
minutes: 180
outcomes:
  - "Combine RAG, tools and bounded control."
  - "Keep every action safe and logged."
  - "Measure it on the golden set."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Assemble the capable assistant

Combine your RAG assistant with tool use and bounded control: an assistant that answers from docs, looks up live order status when asked, drafts replies — all within guards, all logged — and run it through your evaluation harness.

## Concept

This integrates W4 (RAG) and W6 (tools/agents): the assistant answers grounded questions from the help centre and, when a question needs live data, safely calls a tool. Keep it as simple as the task allows — a single tool call where possible, a short bounded loop only where genuinely multi-step. Every tool call is validated and logged; every answer is grounded or clearly a tool result. Then you evaluate the whole thing on your golden set, because added capability must not cost you faithfulness.

## Watch it done

Fatima's assistant answers a policy question from the docs, then for 'where's my order 8842 and can I get a refund?' it looks up the order (tool), checks the refund policy (RAG), and drafts a grounded reply — all logged, all within bounds. She runs the golden set: capability up, faithfulness held. 'Capable and still honest,' she says.

## Lab

1. Integrate RAG + tool use into one assistant with bounded, logged tool calls.
2. Ensure grounded answers for doc questions and safe tool use for live-data questions.
3. Run the assistant through your evaluation harness; confirm faithfulness didn't drop.
4. Commit the assistant, logs and eval results.

## Your variation

Add a guard that refuses tool calls outside the allowed set and logs the attempt — a preview of next week's security work.

## Workplace note

An assistant that is both capable (tools) and honest (grounded, bounded, logged) is a genuine product. You've now built something most teams struggle to get right.
