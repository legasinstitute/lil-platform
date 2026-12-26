---
id: m3-evaluation-report-project
lang: en
title: "Project: an evaluation and fairness report"
minutes: 180
outcomes:
  - "Report a model's quality and fairness for a decision."
  - "State where it works, fails and may harm."
  - "Recommend whether to deploy."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Should we deploy the delay model?

Before we put the late-shipment model in front of dispatchers, write the **evaluation and fairness report** that answers: how good is it, where does it fail, is it fair, and should we deploy it (and how)? This is the go/no-go document, and the responsible core of ML work. Portfolio piece.

## Concept

A deploy-decision report brings weeks 4-9 together:

- **Performance**: honest metrics at the chosen operating point (precision/recall/PR-AUC), vs baseline, with uncertainty; where it is most/least accurate (residual/error analysis).
- **Fairness**: per-group parity, the four-fifths check, any disparity and its source.
- **Robustness & limits**: leakage checked, data gaps, groups under-represented, where it should not be trusted.
- **Intended use & guardrails**: how it should be used (warn, not auto-act), human-in-the-loop, what the thresholds mean, monitoring needed in production (week 12).
- **Recommendation**: deploy / deploy-with-conditions / do-not-deploy, with the conditions and the evidence.

Lead with the recommendation; attach the evidence; be honest about harm and uncertainty. A model's headline accuracy is not the decision — its fairness, failure modes and intended use are.

## Watch it done

Achieng writes it: recall 0.72 at the operating point (beats baseline), weakest on rare rural routes, a rural fairness disparity she is mitigating, leakage checked. Recommendation: **deploy-with-conditions** — as a dispatcher warning only (not auto-action), with the rural threshold adjusted, collecting more rural data, and monitoring in production. Managers can decide from one honest page.

## Lab

1. Write `EVALUATION-REPORT.md`: performance (honest metrics + uncertainty + error analysis), fairness (per-group + four-fifths), robustness/limits (leakage, gaps), intended use and guardrails, and a clear deploy recommendation with conditions.
2. Lead with the recommendation; attach the evidence; be honest about failure and harm.
3. Commit the report and supporting notebook.

## Your variation

Write the "do-not-deploy" version too: what would have to be true (a disparity, an unfixable leak) for your honest answer to be no — showing you would refuse to ship a harmful model.

## Workplace note

An evaluation-and-fairness report that ends in an honest deploy recommendation — grounded in performance, failure modes and fairness, not just a headline metric — is the responsible heart of applied ML. Being the data scientist who writes it, and who will say "do not deploy" when the evidence demands, is what makes ML trustworthy.
