---
id: m3-performance-report-project
lang: en
title: "Project: a performance report"
minutes: 180
outcomes:
  - "Combine back-end and front-end performance findings."
  - "Turn measurements into a decision-ready report."
  - "Recommend where to invest."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Tell the managers if we're ready for peak season

Peak season is coming. Produce a **performance report** that answers, with evidence: can the portal handle expected peak load, is it fast enough for our users' phones and networks, where are the bottlenecks, and what should we fix first? This goes to managers who will decide where to spend. Portfolio piece.

## Concept

A performance report turns measurements into a **decision**:

- **Question & context**: expected peak load (users/requests), the target experience (budget), why it matters now.
- **Method**: how you tested (load test setup, Lighthouse conditions), so results are credible and repeatable.
- **Findings**: the numbers — throughput, latency percentiles, error rate under load; LCP/CLS/INP; the saturation point. Charts where they help.
- **Bottlenecks**: the specific causes (a missing index, a huge bundle), ranked by impact.
- **Recommendations**: what to fix first for the biggest gain, with the expected effect, and whether current capacity meets peak.
- **A clear verdict**: ready / ready-with-fixes / not-ready, with the evidence behind it.

Honest, specific, and prioritised — managers need a decision they can act on, not raw logs.

## Watch it done

Patrick combines his load and front-end results: the API saturates at ~300 concurrent users (peak needs ~450), p95 is 4s there; the front-end LCP is 4.8s on Slow 4G. He ranks fixes: add the missing index (cheap, big load win), halve the bundle (cheap, big front-end win), then scale. Verdict: not-ready, but ready-with-fixes that are small and high-impact. One page a manager can decide from.

## Lab

1. Combine your load-test and front-end-performance findings into `PERFORMANCE-REPORT.md`: question/context, method, findings (with numbers), bottlenecks ranked by impact, prioritised recommendations, and a clear verdict on peak-readiness.
2. Keep it decision-ready: a manager should know what to do after reading it.
3. Commit.

## Your variation

Add a one-paragraph "what we'll re-measure after the fixes" plan — performance work is a loop (measure, fix, re-measure), and saying so shows maturity.

## Workplace note

A clear performance report that ends in a verdict and a prioritised fix list is what turns testing into business value — it lets leaders invest in the right place before an outage, not after. Being the tester who can produce it makes you the person a team relies on at crunch time.
