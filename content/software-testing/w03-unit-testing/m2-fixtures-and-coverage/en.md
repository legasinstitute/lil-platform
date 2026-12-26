---
id: m2-fixtures-and-coverage
lang: en
title: "Fixtures, mocks and coverage"
minutes: 150
outcomes:
  - "Share setup with fixtures."
  - "Isolate code under test with mocks/fakes."
  - "Measure and interpret code coverage."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Test units in isolation, and know what's covered

Some code talks to a database or the network — tests should not. Learn **fixtures** (shared setup) and **mocks/fakes** (stand-ins for dependencies) so a unit test checks one unit in isolation, fast and deterministically. Then measure **coverage** so we know what is not tested — without chasing a meaningless 100%.

## Concept

A **fixture** provides setup/teardown shared by tests:

```python
@pytest.fixture
def store():
    s = DeliveryStore(); s.load(sample_deliveries()); return s
def test_advance(store):
    store.advance("1", "delivered"); assert store.get("1").status == "delivered"
```

A **mock/fake** replaces a slow or external dependency so the unit is tested alone and deterministically:

```python
def test_sync_sends_queued(monkeypatch):
    sent = []
    monkeypatch.setattr(api, "patch", lambda id, data: sent.append((id, data)))
    sync(store); assert sent == [("1", {"status": "delivered"})]
```

Mock at the boundary (the API client, the clock, randomness), not your own logic. **Coverage** (`pytest --cov`) shows which lines/branches ran. Use it to find **untested** code and risky gaps — but coverage is a *guide, not a goal*: 100% coverage with weak assertions proves nothing, and some code is not worth testing. Aim for meaningful coverage of important logic and branches.

## Watch it done

Patrick adds a `store` fixture reused across tests, and a `monkeypatch` fake for the API so sync tests run with no network. `pytest --cov` shows the fee logic 95% covered but the error-handling branch 0% — a real gap; he adds a test for it. He resists padding trivial getters just to hit a number.

## Lab

1. Refactor your tests to use at least one **fixture** for shared setup.
2. Write a test that uses a **mock/fake** (`monkeypatch` or `unittest.mock`) to isolate code from a dependency (API, clock, randomness).
3. Run `pytest --cov`; read the report; add tests for at least one genuinely important **uncovered branch**. Note why some uncovered code is fine to leave.
4. Commit.

## Your variation

Add a fixture that builds a fresh in-memory data set for each test so tests cannot affect each other (test isolation) — and prove it by running the suite in a different order.

## Workplace note

Fixtures, mocking at the boundary, and reading coverage to find real gaps (not to chase 100%) are the skills that make unit tests fast, reliable and meaningful. A tester who understands that coverage is a guide — and tests behaviour, not lines — writes suites teams actually trust.
