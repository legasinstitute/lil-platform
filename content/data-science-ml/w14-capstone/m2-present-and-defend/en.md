---
id: m2-present-and-defend
lang: en
title: "Capstone part 2: present and defend"
minutes: 180
outcomes:
  - "Report the ML system for a decision."
  - "Present the work and its honest limits."
  - "Defend modelling and deployment decisions."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Present it — and defend every honest choice

Finish by presenting the shipment-delay service and defending your decisions the way you would to a review board or an interviewer — honestly, including what it cannot do. This turns the project into a portfolio centrepiece and interview material.

## Concept

Three deliverables:

- **Report / README**: the problem, data, model, honest metrics at the operating point, fairness, deployment and monitoring, and the deploy decision — with the live service and how to run it.
- **Architecture note**: data → pipeline → model → service → monitoring → retrain loop; where fairness, leakage checks and human oversight sit.
- **Demo + defence**: a short walkthrough (clean data to a live `/predict` call and the monitoring), and prepared answers: why this model/target? how do you know the metric is honest (leakage, split)? is it fair, and what did you do? what is the operating point and why? how will you know when it decays? what would you not use it for? what would you do with more time?

Lead with honesty: a clear account of what it does well, where it fails, and why your decisions were sound. Reviewers value a data scientist who knows and states the limits of their own model.

## Watch it done

Achieng demos clean-data-to-live-prediction and the monitoring dashboard, and in a mock review answers crisply: classification because the business acts on late/not; metric honest because leakage-checked and sealed-test; fair after a rural mitigation; operating point favours recall because missed lates cost more; drift-monitored with a retrain trigger; not to be used to auto-deprioritise customers. Honest, confident, defensible.

## Lab

1. Finish the report/README: problem, data, model, honest metrics + operating point, fairness, deployment + monitoring, deploy decision, live/run instructions.
2. Write the architecture note (the full pipeline + monitoring/retrain loop; where fairness, leakage checks and oversight sit).
3. Record a short demo (data → live prediction → monitoring). Prepare answers to six likely questions (model/target choice, metric honesty, fairness, operating point, drift/retrain, misuse/limits).
4. Commit everything.

## Your variation

Write a one-paragraph "limitations and next steps": the honest top three things this service cannot do yet and what you would build next — the mark of a mature data scientist.

## Workplace note

A data scientist is trusted when they can present an ML system honestly, show it working, and defend — or sensibly qualify — every decision from target choice to deployment and fairness. A clear report, an architecture note, a live demo and confident, honest answers are the package that gets the interview and the offer.
