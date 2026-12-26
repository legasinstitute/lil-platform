---
id: m2-loops-and-functions
lang: en
title: "Loops and functions"
minutes: 150
outcomes:
  - "Repeat work with for and while loops over lists, ranges and dictionaries."
  - "Write functions with parameters, return values and docstrings."
  - "Test functions with assert and simple test cases."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Fees for a whole day's deliveries

The depot now wants the fee for every delivery on the day sheet, a total per route, and a warning for any delivery over 500 kg. Reuse your fee function instead of copying it. And this time, test it properly.

## Concept

**Loops**

```python
for route in ["Bo", "Kenema"]:
    print(route)

for i in range(1, 6):        # 1..5
    print(i)

for route, fee in BASE_FEE.items():
    print(route, fee)

attempts = 0
while attempts < 3:
    attempts += 1
```

`break` leaves a loop; `continue` skips to the next item. **Accumulate** totals in a dictionary:

```python
totals = {}
for d in deliveries:
    totals[d["route"]] = totals.get(d["route"], 0) + d["fee"]
```

**Functions** package logic with a name, inputs and an output:

```python
def route_totals(deliveries):
    """Return {route: total fee} for a list of delivery dicts."""
    totals = {}
    for d in deliveries:
        totals[d["route"]] = totals.get(d["route"], 0) + d["fee"]
    return totals
```

One function, one job. Prefer **returning** values over printing inside functions, so they can be reused and tested. Variables inside a function are **local**.

**Testing with assert**

```python
assert calculate_fee("Bo", 12.5, False) == 450
assert route_totals([{"route": "Bo", "fee": 450}, {"route": "Bo", "fee": 465}]) == {"Bo": 915}
```

Later you will use `pytest`; the idea is the same: known inputs, expected outputs, run them every time you change code.

**Interactive:** Loop by loop. Five deliveries go through one small function. Watch a dictionary grow into the day's totals.

## Watch it done

Kwame writes `day_fees.py` with three functions: `calculate_fee` (imported from `fee.py`), `route_totals`, `heavy_deliveries(deliveries, limit=500)`. He writes `test_day_fees.py` with five asserts including an empty day and a single heavy delivery, runs it, finds a bug (heavy check used `>=` instead of `>`), fixes it, reruns.

## Lab

1. Using the 25 deliveries in `CC/W06/day-sheet.py` (a Python list of dictionaries), write `CC/W06/day_fees.py` (reuse `calculate_fee` from your Mission 1 `fee.py`) with `route_totals(deliveries)` (returns a dict of route to total fee; raises `ValueError` for an unknown route), `heavy_deliveries(deliveries)` (returns the IDs over 500 kg) and `summary_lines(deliveries)` (returns a list of text lines for the report, including the grand total).
2. Print the report: each delivery's fee, totals per route, the grand total, and heavy-delivery warnings.
3. Write `CC/W06/test_day_fees.py` with at least six asserts including edge cases (empty list, unknown route raises an error).
4. Run `lil-check cc-w06-m2`.

## Your variation

Rewrite `route_totals` without `dict.get`, then explain which version you prefer and why.

## Check

Answer the questions in this Mission's check.

## Workplace note

Reusable, tested functions are what separate scripts that last from scripts that break the first time someone changes them. Automated tests run in CI pipelines on every change, as on LIL's own repository.
