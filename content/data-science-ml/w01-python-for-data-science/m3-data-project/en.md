---
id: m3-data-project
lang: en
title: "Project: a clean, explored dataset"
minutes: 180
outcomes:
  - "Assemble, clean and document a dataset."
  - "Produce a data dictionary and summary."
  - "Make the dataset ready for modelling."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Get the shipments data ready to model

Before any model, we need a clean, understood dataset. Take the raw KFL shipments data, clean it, document every field and every change, and produce a tidy table ready for the modelling weeks. Garbage in, garbage out — this groundwork decides whether the models are worth anything. Portfolio piece.

## Concept

Getting data model-ready is most of real data science:

- **Load and combine** the raw sources into one table (shipments + routes + outcomes).
- **Clean**: fix types, handle missing values (decide per column: drop, fill, or flag — and say why), remove duplicates and impossible values, standardise categories ("Freetown"/"freetown ").
- **Document**: a **data dictionary** — each column's name, type, meaning, units, and allowed values; and a **cleaning log** — every change and its reason, so the work is reproducible and trustworthy.
- **Tidy**: one row per observation (a shipment), one column per variable, so models and pandas can use it directly (Wickham's tidy data).
- Save the clean table and keep the raw data untouched (never clean in place).

Honest documentation of what you changed is what lets anyone (including future you) trust the dataset.

## Watch it done

Achieng combines three CSVs, parses dates, fills missing distances from the routes table (and flags the ones she estimated), drops impossible negative delays (logging how many), standardises city names, and writes the data dictionary and cleaning log. The clean, documented table is now something the team can model on with confidence.

## Lab

1. Load and combine the raw KFL data into one tidy table (one row per shipment).
2. Clean it: types, missing values (decide and justify per column), duplicates, impossible values, inconsistent categories — logging every change.
3. Write a `data-dictionary.md` (each column: name, type, meaning, units, allowed values) and a cleaning log.
4. Save the clean dataset (keep raw untouched). Commit the notebook, dictionary and log.

## Your variation

Add a short "fitness for purpose" note: for the goal of predicting late shipments, what is this dataset missing or weak on (e.g. no weather, few rural routes)? Naming limits up front is a mark of a good data scientist.

## Workplace note

A clean, tidy, documented dataset with a cleaning log is the foundation every model sits on — and the step beginners skip and regret. A data scientist who does this carefully, and is honest about the data's limits, produces models the business can actually trust.
