---
id: m3-cleaning-log-and-data-dictionary
lang: en
title: "Cleaning log and data dictionary (module proof)"
minutes: 210
outcomes:
  - "Document every cleaning decision."
  - "Write a data dictionary."
  - "Make data handover easy."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Write it down

Write the cleaning log and a data dictionary for the deliveries data. This is your module proof.

## Concept

**Cleaning log** sections: Source (file, date received, who sent it), Problems found (with counts from profiling), Rules applied (in order), Rows removed (how many and why), Checks (totals before and after, tests run).

**Data dictionary**: one row per column: `column, type, description, allowed_values` (for example office: text; KFL office that handled the delivery; Freetown, Accra, Lagos, Nairobi). It is the single place anyone checks what a field means.

**Interactive:** The log and the dictionary. Two small documents answer two questions that will certainly come.

## Watch it done

Achieng's dictionary line: "actual_hours, number, hours from pickup to delivery; blank for returned parcels; 0 to 200".

## Lab: module proof

1. Write `DATA/D6/cleaning-log.md` (200+ words) with sections Source, Problems found, Rules applied, Rows removed, Checks.
2. Write `DATA/D6/data-dictionary.csv` (`column,type,description,allowed_values`) for all 13 columns.
3. Run `lil-check da-d6-m3`, then submit for tutor review.

## Your variation

Send your dictionary to a friend and ask which description was unclear.

## Check

Answer the questions in this Mission's check.

## Workplace note

Data dictionaries and cleaning logs are requested in audits and data governance programmes.
