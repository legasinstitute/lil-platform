---
id: m2-nlp-project
lang: en
title: "Project: a message triage model"
minutes: 180
outcomes:
  - "Build an end-to-end text classifier."
  - "Evaluate it honestly and handle imbalance."
  - "Document its limits and intended use."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Auto-triage customer messages

Build a **message triage** model end to end: classify incoming customer messages into categories so they route to the right team, evaluated honestly, with a model card. Support staff will rely on it, so be clear about where it fails and how it should be used. Portfolio piece.

## Concept

End to end for text, same discipline as before:

- **Data**: labelled messages, with the categories defined precisely (what exactly is a "complaint"?). Check class balance — some categories are rare.
- **Pipeline**: TF-IDF + classifier in a scikit-learn `Pipeline`; fit on train only.
- **Evaluate**: per-class precision/recall/F1 and a confusion matrix on a held-out set — not accuracy (imbalanced). See which categories it confuses.
- **Operating use**: decide what happens on low confidence — route to a human rather than guess. A triage model should **assist** routing, with a fallback, not silently misfile.
- **Model card**: categories, data, metrics per class, confusions, limits (sarcasm, new topics, languages — Krio/English mix matters here), intended use (assist + human fallback).

## Watch it done

Achieng defines the categories, builds the TF-IDF+LogReg pipeline, and evaluates per class: strong on complaint/query, weak on a rare "other" class it confuses with queries. She routes low-confidence messages to a human, and documents that the model struggles with mixed Krio/English and sarcasm — so it assists, never auto-closes a message.

## Lab

1. Define the categories precisely; assemble labelled messages; check class balance.
2. Build a TF-IDF + classifier `Pipeline`; evaluate per-class (precision/recall/F1 + confusion matrix) on a held-out set.
3. Add a low-confidence → human fallback rule. Write `MODEL-CARD.md`: categories, per-class metrics, confusions, limits (language mix, sarcasm), intended use.
4. Commit the notebook, pipeline and model card.

## Your variation

Add a tiny error analysis: pull ten misclassified messages and categorise *why* they were wrong (ambiguous, rare class, mixed language, sarcasm) — the input that would guide improving the model.

## Workplace note

An honest, documented text-triage model with a human fallback for low confidence is a genuinely useful, safe NLP product — and documenting its language and context limits (crucial in a multilingual setting) is responsible practice. "Assist with a fallback, don't auto-act" is the right posture for an imperfect classifier affecting people.
