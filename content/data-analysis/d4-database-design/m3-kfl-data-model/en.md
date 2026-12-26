---
id: m3-kfl-data-model
lang: en
title: "KFL data model (module proof)"
minutes: 240
outcomes:
  - "Document a data model with an ER diagram."
  - "Explain keys, relationships and constraints."
  - "Record design decisions."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Document our model

Document the KFL delivery database (deliveries, customers, drivers, offices) so new analysts understand it. This is your module proof.

## Concept

**ER diagram in Mermaid** (renders on GitHub and in many editors):
```mermaid
erDiagram
  CUSTOMER ||--o{ DELIVERY : places
  DRIVER ||--o{ DELIVERY : carries
  OFFICE ||--o{ DRIVER : employs
```
`||--o{` means one to zero-or-many.

**Data model document** sections: Entities (what each table holds, one row = ?), Keys (primary and foreign), Relationships, Constraints (NOT NULL, allowed values such as status in delivered/returned, ranges such as rating 1-5), Decisions (why, and what you would change: for example an offices table instead of text).

**Interactive:** The KFL model. Four entities and three lines. Then ask the model questions it cannot answer yet.

## Watch it done

Achieng's decision: "Office is stored as text in three tables. We should add an offices table with a key so spellings cannot drift."

## Lab: module proof

1. Write `DATA/D4/erd.md` with a Mermaid erDiagram of at least four entities and three relationships.
2. Write `DATA/D4/data-model.md` (250+ words) with sections Entities, Keys, Relationships, Constraints, Decisions.
3. Run `lil-check da-d4-m3`, then submit for tutor review.

## Your variation

Add a status_updates table to your diagram (one delivery, many updates).

## Check

Answer the questions in this Mission's check.

## Workplace note

Data model documentation is the map every analyst wishes they had on their first day.
