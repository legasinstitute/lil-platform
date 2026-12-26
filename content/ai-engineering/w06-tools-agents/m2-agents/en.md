---
id: m2-agents
lang: en
title: "Agents: loops, planning, and when not to use them"
minutes: 150
outcomes:
  - "Build a bounded agent loop."
  - "Add stopping conditions and guards."
  - "Judge when an agent is the wrong tool."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Build an agent — and know its risks

An agent is a model in a loop that can call tools until a task is done. Build a small, bounded one for a multi-step support task — and learn the hard discipline of limiting it, because an unbounded agent is a way to burn money and cause harm.

## Concept

An **agent** = model + tools + a loop: the model plans, calls a tool, sees the result, decides the next step, repeats until done. Agents handle multi-step tasks (look up the order, check the policy, draft the reply) but are riskier and costlier than a single call: they can loop forever, rack up cost, take wrong actions, and compound errors. So you bound them — a **max step count**, a cost ceiling, allowed-tools only, and a clear stop condition — and you prefer a simple pipeline when the steps are fixed. The senior skill is knowing when *not* to reach for an agent.

## Watch it done

Fatima builds an agent for 'resolve this ticket': it looks up the order, checks the refund policy, and drafts a reply. She caps it at 6 steps and a cost limit, allows only read tools, and makes it stop when it has a draft. She shows a version with no cap spinning in a loop. 'Most tasks don't need an agent,' she says. 'When you do use one, put it on a short leash.'

## Lab

1. Build a bounded agent loop for a multi-step support task using your tools.
2. Add a max-step limit, a cost/latency ceiling, an allowed-tools list, and a clear stop condition.
3. Demonstrate it completing the task within bounds.
4. Write a short note: for which tasks is an agent justified vs a fixed pipeline? Commit both.

## Your variation

Make the agent log its plan and each step so its reasoning is auditable — you must be able to see why it did what it did.

## Workplace note

Engineers who bound their agents and reserve them for genuinely multi-step work ship reliable systems. Those who wrap everything in an unbounded agent ship slow, expensive, unpredictable ones.
