---
id: m2-cloud-cost
lang: en
title: "Cost awareness: operations that don't bankrupt the company"
minutes: 120
outcomes:
  - "Reason about what drives cost."
  - "Measure and attribute spend."
  - "Reduce cost without hurting reliability."
kit: "lil-cloud-devops@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mohamed Kamara
**Subject:** Keep the bill honest

Cloud and compute cost is an engineering concern — runaway bills kill projects. Learn what drives cost in a stack like KFL's, how to measure and attribute it, and how to cut it (right-sizing, autoscaling, cleanup) without sacrificing the reliability you just engineered.

## Concept

Cost is a design and operations variable. Main drivers: **compute** (instances/containers running — right-size them; autoscale so you pay for what you use; turn off non-production out of hours), **storage and data transfer** (often surprising — egress especially), and **waste** (forgotten resources, over-provisioned everything, unattached volumes). You **measure and attribute** cost (tag resources so you know what each service/environment costs) and then reduce it deliberately, always weighing cost against the reliability targets (W9) — the cheapest option that still meets the SLO wins. Cost-blind engineering gets features cancelled; cost-aware engineering keeps them alive.

## Watch it done

Mohamed tags resources so cost is attributable per service and environment, finds an over-provisioned service and a forgotten volume, right-sizes and cleans up, and sets non-production to shut down out of hours — cutting spend sharply while holding the SLO. 'Reliability and cost are both engineering,' he says. 'You optimise both, together.'

## Lab

1. Analyse what drives cost in a KFL-like stack (compute, storage, transfer, waste).
2. Describe how to measure and attribute spend (tagging) per service/environment.
3. Propose (or implement) concrete reductions: right-sizing, autoscaling, cleanup, out-of-hours shutdown.
4. Show the reductions don't breach the SLO; commit the cost analysis and changes.

## Your variation

Add a 'cost guardrail' idea: a budget alert that warns before spend spikes — the cost equivalent of a reliability alert.

## Workplace note

Cost-aware operations keep projects financially viable. An engineer who can cut the bill without hurting reliability is directly valuable to the business — and far rarer than one who can only make things work regardless of cost.
