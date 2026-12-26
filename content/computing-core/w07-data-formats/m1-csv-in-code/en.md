---
id: m1-csv-in-code
lang: en
title: "CSV and spreadsheets in code"
minutes: 150
outcomes:
  - "Read and write CSV with Python's csv module, handling headers, quoting and encodings."
  - "Clean messy data: types, missing values, duplicates."
  - "Produce summaries a spreadsheet user can open."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The shipments export every Monday

Every Monday Hawa exports last week's shipments from the courier portal as CSV and spends two hours cleaning it in Excel before she can answer anything. Automate the cleaning and the summary. The export is messy, and it will stay messy.

## Concept

**CSV** (comma-separated values) is plain text: one row per line, fields separated by commas, with quotes around fields that contain commas or line breaks. Spreadsheets open it directly. It has **no types**: everything is text until you convert it.

```python
import csv
with open("shipments.csv", newline="", encoding="utf-8-sig") as f:   # utf-8-sig removes Excel's BOM
    rows = list(csv.DictReader(f))          # each row is a dict keyed by the header
print(rows[0]["shipment_id"], len(rows))

with open("summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["route", "shipments", "total_kg"])
    w.writeheader()
    w.writerows(summary_rows)
```

Always pass `newline=""` to `open` for CSV, or Windows gets blank lines. Excel on Windows may save CSV in Windows-1252 rather than UTF-8; try UTF-8 first and fall back.

**Cleaning** (decide rules, apply them in code, count what you changed):

- **Types:** `"1,250.5 kg"` → `1250.5`; dates in mixed formats → `date` objects (`datetime.strptime`).
- **Whitespace and case:** `" bo "` → `"Bo"`.
- **Missing values:** skip, fill with a default, or flag; never silently invent data.
- **Duplicates:** same shipment ID twice → keep one, log the other.
- **Validation:** route must be known; weight must be positive.

Keep the **raw file untouched**; write a clean file and a **cleaning log** of every change.

**pandas** is the standard data-analysis library and is worth learning later; the `csv` module teaches you what is really in the file and needs no installation.

**Interactive:** Messy rows become clean rows. Six real rows from an export. Apply one rule at a time and write down what you changed.

## Watch it done

Kwame writes `clean_shipments.py`: reads the export with a fallback encoding, normalises route names with a mapping, parses weights and dates, drops exact duplicate IDs, sends invalid rows to `rejected.csv` with a reason, writes `clean.csv` and `summary.csv`, and prints: "1,204 rows read, 1,187 clean, 9 duplicates, 8 rejected".

## Lab

1. Run `lil-check seed cc-w07`. It creates `CC/W07/shipments-export.csv` (1,200 invented rows with planted problems), `api-samples/` and `logs/`.
2. Write `clean_shipments.py` that produces `clean.csv`, `rejected.csv` (with a `reason` column), `summary.csv` (shipments and total kg per route per day) and prints the counts.
3. The raw file must be unchanged afterwards (lil-check compares hashes).
4. Run `lil-check cc-w07-m1`. It compares your counts and summary with its own.

## Your variation

Hawa asks why you did not just "fix the bad rows by guessing". Write three sentences on why rejected rows are reported, not guessed.

## Check

Answer the questions in this Mission's check.

## Workplace note

Data cleaning takes most of the time in real data work. Documented, repeatable cleaning (code plus a log) is what makes a report trustworthy and auditable; manual spreadsheet fixes cannot be checked or repeated.
