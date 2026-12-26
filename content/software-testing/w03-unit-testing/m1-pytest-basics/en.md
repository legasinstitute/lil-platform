---
id: m1-pytest-basics
lang: en
title: "pytest basics"
minutes: 150
outcomes:
  - "Write and run tests with pytest."
  - "Assert, parametrise and test exceptions."
  - "Structure a test suite."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Automate the fee tests

Your designed fee cases are run by hand today — slow and skipped under pressure. Automate them with **pytest**, Python's testing framework, so the whole set runs in a second on every change. Turn your week-2 decision table and boundaries into real automated tests.

## Concept

**pytest** runs functions named `test_*` and reports pass/fail. A test is arrange-act-assert:

```python
from fees import delivery_fee          # the code under test

def test_normal_parcel():
    assert delivery_fee("Bo", 8) == 90          # arrange+act+assert

def test_urgent_multiplier():
    assert delivery_fee("Bo", 8, urgent=True) == 135
```

**Parametrise** to turn your decision table into many cases from one function:

```python
import pytest
@pytest.mark.parametrize("city,kg,urgent,expected", [
    ("Freetown", 2, False, 50), ("Freetown", 5, False, 50), ("Freetown", 5.01, False, 70), ...
])
def test_fee(city, kg, urgent, expected):
    assert delivery_fee(city, kg, urgent) == expected
```

**Test exceptions** (the error cases you designed):

```python
def test_negative_weight_raises():
    with pytest.raises(ValueError):
        delivery_fee("Bo", -2)
```

Run with `pytest` (or `pytest -v`). Keep tests in a `tests/` folder, one assertion idea per test, named by behaviour.

## Watch it done

Patrick puts the fee code (or a Python port) under test, writes a parametrised test fed by his decision table, adds boundary cases (4.99, 5, 5.01) and exception cases. `pytest -v` runs 25 cases in under a second — and a boundary case is red, exposing the off-by-one his manual testing had tolerated. He reports the bug and keeps the test as the regression guard.

## Lab

1. Put the fee logic under test (the Web Dev code, a provided build, or a short Python port). Create a `tests/` folder.
2. Write a **parametrised** test driven by your week-2 decision table, plus boundary cases and at least two exception cases (`pytest.raises`).
3. Run `pytest -v`; make genuine passes green and report any real failure as a bug (keep the failing test as the guard).
4. Commit.

## Your variation

Add a test that would have caught a bug you found in week 1 or 2, and confirm it is red against the buggy behaviour and green once fixed — a regression test.

## Workplace note

Turning designed cases into automated pytest suites is the daily work of a test-automation engineer. Parametrised tests from a decision table, plus exception tests for the error paths, give fast, repeatable confidence — and are exactly what teams expect you to produce.
