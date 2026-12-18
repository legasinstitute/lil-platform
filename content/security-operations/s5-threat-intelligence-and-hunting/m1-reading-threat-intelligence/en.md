---
id: m1-reading-threat-intelligence
lang: en
title: "Reading threat intelligence"
minutes: 180
outcomes:
  - "Explain the intelligence cycle and strategic, operational, tactical and technical intelligence."
  - "Extract indicators and behaviours from a report with their confidence and handling rules."
  - "Judge what is worth acting on using the Pyramid of Pain, source reliability and TLP."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** GRAIN TIDE report from the ISAC

Our sector sharing group (ISAC) sent a report on a group they call GRAIN TIDE that targets logistics firms like us. Read it properly: pull out what we can search for, what behaviour we can hunt for, how much we should trust each part, and who we may share it with.

## Concept

**Intelligence** is information analysed so that someone can make a decision. The **intelligence cycle**: direction (what do we need to know?), collection, processing, analysis, dissemination, feedback.

**Levels**

| Level | For | Example |
|---|---|---|
| Strategic | executives | "logistics firms in West Africa are targeted for customs fraud" |
| Operational | SOC and IR leads | "GRAIN TIDE phishes with fake parcel tracking, then uses scheduled tasks" |
| Tactical | analysts, detection engineers | techniques and procedures (TTPs) |
| Technical | tools | indicators: domains, IPs, hashes |

**The Pyramid of Pain** (David Bianco, 2013) ranks indicators by how much it costs the attacker when you detect them: hash values (trivial to change), IP addresses, domain names, network and host artefacts, tools, and at the top **TTPs** (hard to change). Indicators expire quickly; behaviour lasts. Use both: sweep for indicators now, hunt and detect behaviour for the long term.

**Trust**: the **Admiralty system** grades the source's reliability A (reliable) to F (cannot judge) and the information's credibility 1 (confirmed) to 6 (cannot judge). Reports also give **confidence** per judgement and per indicator. Carry confidence through: a low-confidence shared-hosting IP must not become a blocking rule.

**Handling: Traffic Light Protocol (TLP 2.0)** from FIRST: **TLP:RED** (named recipients only), **TLP:AMBER+STRICT** (the recipient's organisation only), **TLP:AMBER** (the organisation and its clients who need to know to protect themselves), **TLP:GREEN** (the community, not public), **TLP:CLEAR** (no limit). Everything derived from a report keeps its label.

**Visual:** the interactive "Pyramid of Pain" lets you drop each GRAIN TIDE indicator and behaviour onto its level and shows how long each typically stays useful.

## Watch it done

Wanjiru reads the key judgements first and notes the source grade B2. She copies each indicator with its confidence and marks 192.0.2.150 "low: shared hosting, do not block". She maps four behaviours to ATT&CK and writes a five-line summary marked TLP:AMBER for the SOC: "Sweep the indicators for the last 30 days; hunt scheduled tasks that run rundll32 on DLLs in AppData; look for 5-minute HTTPS beacons. The domains will change; the behaviour will not."

## Lab

1. Run `lil-check seed soc-s5` and read `SOC/S5/intel/grain-tide-report.md`.
2. Write `SOC/S5/m1/intel.csv` (`type,value,confidence,source`) with every indicator and its confidence.
3. Write `SOC/S5/m1/ttps.csv` (`technique,name,evidence`) for every behaviour in the report.
4. Write `SOC/S5/m1/summary.md`: TLP label, what to do now, what to hunt, and why behaviour matters more than indicators.
5. Run `lil-check soc-s5-m1`.

## Your variation

A partner logistics firm (not a KFL client) asks you for the indicators. The report is TLP:AMBER. What can you do?

## Check

Answer the questions in this Mission's check.

## Workplace note

Analysts who can turn a long report into a short, correctly labelled action list are rare and valued. Respecting TLP is also a matter of trust: a sharing group will stop sharing with an organisation that leaks.
