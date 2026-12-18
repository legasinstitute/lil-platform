---
id: m1-variables-types-conditions
lang: en
title: "Variables, types and conditions"
minutes: 150
outcomes:
  - "Set up Python 3.12+ and VSCodium (or VS Code) and run scripts from the terminal and the editor."
  - "Use variables, numbers, strings, booleans, lists and dictionaries."
  - "Make decisions with if, elif and else, and convert input safely."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The delivery-fee calculator

Drivers keep phoning the office to ask what to charge for small deliveries. The rules are simple but nobody remembers them. Write a small Python program the depot staff can run: type the route and weight, get the fee. It is your first Python, so we keep it simple and correct.

## Concept

**Set up**

- Ubuntu: `python3 --version` (3.12 ships with Ubuntu 24.04). Windows: `winget install --id Python.Python.3.13 -e`, then `py --version`.
- Editor: **VSCodium** (the open-source build of VS Code) with the Python extension. Run a file with `python3 fee.py` (Windows: `py fee.py`).

**Values and types**

```python
route = "Bo"              # str
weight_kg = 12.5          # float
pallets = 3               # int
urgent = True             # bool
routes = ["Bo", "Kenema", "Makeni"]                 # list
base_fee = {"Bo": 450, "Kenema": 600, "Makeni": 380} # dict: key -> value
print(f"{route}: {base_fee[route]} per delivery")   # f-string
```

`type(x)` tells you the type. `int("12")` and `float("12.5")` convert text to numbers; they raise an error for bad input like `"twelve"`.

**Decisions**

```python
if weight_kg <= 0:
    print("Weight must be positive")
elif weight_kg <= 20:
    fee = base_fee[route]
else:
    fee = base_fee[route] + (weight_kg - 20) * 15
```

Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`; combine with `and`, `or`, `not`. **Indentation is part of the syntax**: four spaces per level.

**Input and errors**

```python
text = input("Weight in kg: ")
try:
    weight_kg = float(text)
except ValueError:
    print("Please type a number, for example 12.5")
```

Check membership with `in`: `if route not in base_fee: ...`

**Visual:** the linked view "Code and variables" steps through the fee program line by line with a panel showing every variable's current value and type.

## Watch it done

Kwame writes `fee.py` with the KFL rules (base fee by route; up to 20 kg included; 15 per extra kg; urgent adds 25%; unknown route gives a clear message), runs it for Bo 12.5 kg, Kenema 30 kg urgent, and "Lungi", and shows each output and why.

## Lab

1. Run `lil-check seed cc-w06`. It creates `CC/W06/` with the fee rules (`fee-rules.md`) and a starter `fee.py`.
2. Complete `fee.py` so it asks for route, weight and urgent (y/n), validates each input with a clear message, and prints the fee rounded to a whole number.
3. Test it with the 10 cases in `fee-cases.csv` by hand and record your results.
4. Run `lil-check cc-w06-m1`. It imports your `calculate_fee(route, weight_kg, urgent)` function and checks it against the 10 cases plus 20 hidden ones.

## Your variation

Kwame wants a minimum fee of 300 for any delivery. Where exactly do you add it, and why there?

## Check

Answer the questions in this Mission's check.

## Workplace note

Python is the most common language for automation in IT operations, security, data and AI. Even "small" tools like this one must validate input and fail with helpful messages: real users type unexpected things.
