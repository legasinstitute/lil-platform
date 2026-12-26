---
id: m3-records-of-processing-and-dpia
lang: en
title: "Records of processing and a DPIA (module proof)"
minutes: 300
outcomes:
  - "Build records of processing activities."
  - "Carry out a data protection impact assessment."
  - "Recommend measures and a decision."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Know what we process

Regulators can ask for our records of processing at any time, and the new driver-tracking app needs a DPIA. Do both. This is your module proof.

## Concept

**Records of processing activities (ROPA)**: for each activity, purpose, lawful basis, data categories, data subjects, recipients (including processors and transfers abroad), retention, and security measures. KFL columns: `activity, purpose, lawful_basis, data_categories, data_subjects, recipients, retention, security`.

**Data protection impact assessment (DPIA)**: required before processing likely to create high risk (large-scale monitoring, location tracking of workers, sensitive data, new technology). Sections: Description, Necessity and proportionality, Risks to people, Measures, Residual risk, Decision (and whether to consult the regulator).

The driver-tracking app collects drivers' GPS location during shifts. Think about drivers' privacy outside work hours, who sees the data, how long it is kept, and less intrusive options.

**Interactive:** The risk table of a DPIA. KFL wants to see its drivers on a map. Before the app starts, ask what it does to the drivers.

## Watch it done

Ngozi's DPIA measure: "Tracking switches off automatically at the end of a shift; location history deleted after 30 days; drivers can see their own data."

## Lab: module proof

1. Write `GRC/G7/ropa.csv` with at least six processing activities and all eight columns.
2. Write `GRC/G7/dpia.md` (350+ words) for the driver-tracking app with sections Description, Necessity, Risks to people, Measures, Residual risk, Decision.
3. Run `lil-check grc-g7-m3`, then submit for tutor review.

## Your variation

List three less intrusive alternatives to continuous GPS tracking.

## Check

Answer the questions in this Mission's check.

## Workplace note

ROPAs and DPIAs are the daily tools of privacy professionals.
