---
id: m1-responsible-ml
lang: en
title: "Responsible machine learning"
minutes: 180
outcomes:
  - "Identify ethical risks in an ML system."
  - "Apply a governance framework."
  - "Decide responsibly whether and how to deploy."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** The responsibility that comes with the model

Our model affects customers and drivers. Before it is fully trusted, think through the ethics and governance: what could go wrong, who could be harmed, who is accountable, and what controls keep it honest. This is not an add-on — it is part of doing ML properly.

## Concept

**Responsible ML** asks, throughout the lifecycle, who could be harmed and how:

- **Fairness** (week 9): does it disadvantage a group? (Re-use your fairness work.)
- **Transparency & explainability**: can affected people get an explanation? Is a model card published for those who rely on it?
- **Privacy & consent**: is personal data minimised, secured, used as people expect? (Ties to GRC/privacy.)
- **Accountability & human oversight**: who is responsible for its decisions? Is there human-in-the-loop for consequential actions, and a way to appeal or correct a wrong prediction?
- **Safety & misuse**: could it be used beyond its intended purpose, or cause harm if wrong? Automation bias (people over-trusting it) is a real risk.

**Governance frameworks** give structure: the **NIST AI Risk Management Framework** (Govern, Map, Measure, Manage) and **ISO/IEC 42001** (an AI management system); the **EU AI Act** classifies systems by risk and imposes duties on higher-risk ones. You do not need to memorise them — you use them to ask the right questions and record the answers. The goal is a system that is fair, transparent, accountable, and overseen by humans for consequential decisions.

## Watch it done

Achieng runs the delay model through NIST's four functions: she maps the context and who is affected, measures performance and fairness (reusing earlier work), manages risks (human-in-the-loop, a rural-fairness mitigation, monitoring), and governs (an owner is accountable, a model card is published, an appeal route exists). She flags automation bias — dispatchers must not blindly obey the warning.

## Lab

1. Do a responsible-ML review of your delay/triage model: list the ethical risks (fairness, transparency, privacy, accountability, safety/misuse, automation bias) and who could be harmed.
2. Map it to a framework (NIST AI RMF's Govern/Map/Measure/Manage, or ISO 42001) — what each function requires here.
3. For each significant risk, state a control (human-in-the-loop, model card, appeal route, monitoring, data minimisation).
4. Write `RESPONSIBLE-ML.md`; commit.

## Your variation

Describe a realistic way the model could be **misused** at KFL (e.g. using late-risk to quietly deprioritise certain customers) and the governance control that would prevent it — thinking about harm beyond accuracy.

## Workplace note

Thinking through fairness, transparency, accountability, privacy and misuse — and recording it against a recognised framework — is now expected of anyone shipping ML, and increasingly required by law. A data scientist who builds responsibility in, and names the controls, builds systems organisations and regulators can trust.
