---
id: m1-numpy-and-notebooks
lang: en
title: "NumPy and notebooks"
minutes: 180
outcomes:
  - "Work in a Jupyter notebook."
  - "Use NumPy arrays for fast numeric work."
  - "Vectorise instead of looping."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno, Head of Data (Nairobi)
**Subject:** The tools we work in

Welcome to the data team. We live in **notebooks** and compute with **NumPy**. Before any modelling, get fluent: load KFL's shipment numbers into arrays and compute summaries fast, the way data scientists actually work — vectorised, not with slow Python loops.

## Concept

A **Jupyter notebook** mixes code, output and notes in cells you run one at a time — ideal for exploring data. Start it with `jupyter lab`.

**NumPy** gives fast numeric **arrays**. Operations apply to whole arrays at once (**vectorised**), which is both shorter and far faster than looping:

```python
import numpy as np
delays = np.array([2, 0, 5, 1, 0, 8])       # hours late per shipment
delays.mean(), delays.max(), (delays > 0).mean()   # avg, worst, % late
late = delays[delays > 3]                    # boolean indexing
```

Vectorised code (`delays * 1.5`) replaces a `for` loop, runs in optimised C, and reads like maths. You will use arrays constantly — as the numbers behind every pandas column and every model's inputs.

## Watch it done

Achieng loads a day's delay hours into a NumPy array, computes the mean, the 90th percentile (`np.percentile(delays, 90)`), and the share late in one line each. She shows the same thing with a Python loop — ten lines, slower — and deletes it. Notebook cells let her try, see output, and adjust in seconds.

## Lab

1. Start Jupyter. Load a set of KFL delay figures into a NumPy array (make realistic data or use a provided file).
2. Compute mean, median, max, the 90th percentile, and the share of shipments that were late — each vectorised, no Python loops.
3. Use boolean indexing to pull out the late shipments. Add markdown notes explaining each result.
4. Commit the notebook (and a `.py` export).

## Your variation

Generate 10,000 random delays and time a vectorised sum versus a Python-loop sum (`%timeit`); report how much faster NumPy is and why.

## Workplace note

Fluency in notebooks and vectorised NumPy is the baseline of data-science work — it is how you explore and compute at the speed the job needs. Reaching for a loop where an array operation exists is the first thing that marks a beginner.
