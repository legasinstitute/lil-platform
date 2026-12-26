---
id: m2-building-charts
lang: en
title: "Building charts"
minutes: 210
outcomes:
  - "Build charts in Python with matplotlib."
  - "Title and label charts properly."
  - "Save charts for reports."
kit: "lil-data@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-19}
---

## Ticket

**From:** Achieng Otieno, Head of Data
**Subject:** Charts for the pack

Build four charts for the managers' pack: on-time rate by office (bar), monthly revenue (line), delivery-time distribution (histogram), and one of your choice.

## Concept

```python
import matplotlib.pyplot as plt
rate = dl.groupby("office")["on_time"].mean().sort_values() * 100
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(rate.index, rate.values, color="#1F7A78")
ax.set_xlabel("On-time rate (%)"); ax.set_xlim(0, 100)
ax.set_title("Lagos has the lowest on-time rate (Jan-Jun 2027)")
fig.tight_layout(); fig.savefig("charts/ontime_by_office.png", dpi=150)
```
Calc charts are fine too (export as PNG). Optional: Metabase (open source) builds dashboards from SQL if you can run it with Docker; nothing in the course requires it.

**charts.md**: one line per chart: file name, question it answers, the insight.

**Interactive:** What makes a chart good. The same four bars five times. Each line of code removes a question the reader would have.

## Watch it done

Achieng uses KFL's teal for all bars and coral only for Lagos, the one the managers must notice.

## Lab

1. Save at least four PNG charts in `DATA/D8/charts/`.
2. Write `DATA/D8/charts.md` with one line per chart naming its file, question and insight.
3. Run `lil-check da-d8-m2`.

## Your variation

Redraw one chart so it works for colour-blind readers (check with a simulator).

## Check

Answer the questions in this Mission's check.

## Workplace note

Charts made in code are repeatable every month with one command.
