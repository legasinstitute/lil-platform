---
id: m2-control-themes
lang: en
title: "Control themes"
minutes: 150
outcomes:
  - "Describe the four Annex A themes."
  - "Classify controls by theme."
  - "Explain that controls are chosen by risk."
kit: "lil-grc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Ngozi Eze, Head of Risk and Compliance
**Subject:** Sort the controls

I listed sixteen controls we use or plan (`controls.csv`), in our own words. Sort them into the four themes used by ISO/IEC 27001:2022 Annex A.

## Concept

Annex A of ISO/IEC 27001:2022 lists **93 reference controls** in **four themes**:
- **Organizational** (37): policies, roles, asset management, supplier relationships, incident management, threat intelligence, compliance.
- **People** (8): screening, terms of employment, awareness and training, disciplinary process, remote working, reporting events.
- **Physical** (14): perimeters, entry controls, clear desk, equipment protection, cabling, secure disposal.
- **Technological** (34): endpoint devices, access rights, authentication, malware protection, backup, logging, monitoring, network security, secure development.

Controls are **not all compulsory**: you choose those needed to treat your risks, compare with Annex A so nothing important is missed, and justify inclusions and exclusions in the **Statement of Applicability** (SoA).

**Interactive:** Four themes. 93 controls in four boxes. Put one stolen laptop into all four of them.

## Watch it done

Ngozi places A5, security requirements in supplier agreements: organizational. A7, protecting cabling: physical.

## Lab

1. Read `GRC/G3/controls.csv`.
2. Write `GRC/G3/themes.csv` (`id,theme`) with `organizational`, `people`, `physical`, `technological`.
3. Run `lil-check grc-g3-m2`.

## Your variation

Pick one theme and list three controls you have seen at a workplace or school.

## Check

Answer the questions in this Mission's check.

## Workplace note

Mapping controls to frameworks is daily work in audits and certification projects.
