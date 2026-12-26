---
id: m1-testing-http-apis
lang: en
title: "Testing HTTP APIs"
minutes: 180
outcomes:
  - "Send requests and assert on status and body."
  - "Test the API contract: success and error responses."
  - "Automate API tests with pytest + requests."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Test the parcels API directly

The UI is only one client of the API; bugs often live in the API itself. Test the KFL parcels API directly: that each endpoint returns the right status and body for good input, and the right errors for bad input. Automate it so it runs in CI. APIs are faster and more stable to test than the UI — test here first.

## Concept

An API test sends an HTTP request and asserts on the **status code** and **response body**. With `requests` + `pytest`:

```python
import requests
BASE = "http://localhost:3000"

def test_list_parcels():
    r = requests.get(f"{BASE}/parcels")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_create_requires_fields():
    r = requests.post(f"{BASE}/parcels", json={"city": "Bo"})   # missing id
    assert r.status_code == 400

def test_get_unknown_is_404():
    assert requests.get(f"{BASE}/parcels/NOPE").status_code == 404
```

Test the **contract** for each endpoint: the happy path (right status, right shape/values), and every error path you designed (400 bad input, 404 missing, 401/403 auth). Check the **body shape** (required fields present, types right), not just the status. Use a fixture for the base URL and any auth token, and a clean test data state per run. Validate against the API's documented contract (week-6 of Web Dev, or a spec).

## Watch it done

Patrick writes API tests for list/get/create/update: 200 and a list for GET; 201 and the new parcel for a valid POST; 400 for a missing field; 404 for an unknown id; and that an update actually changes the stored value (GET after PATCH). A 400 case is red — the API creates a parcel with a missing city instead of rejecting it. He reports it with the exact request.

## Lab

1. With `pytest` + `requests`, test the parcels API: each endpoint's happy path (status + body shape/values) and its error paths (400/404, and auth if present).
2. Include a test that a change persists (e.g. GET after PATCH shows the new status).
3. Use fixtures for the base URL/token and reset test data per run. Report any real contract violation as a bug.
4. Run with `pytest`; commit.

## Your variation

Add a schema check: assert each parcel object in a response has the required fields with the right types (a small helper or `jsonschema`), so a shape change is caught automatically.

## Workplace note

API tests are the sweet spot of automation — faster and far more stable than UI tests, and they catch bugs before they ever reach a screen. A tester who can validate an API's contract, success and error paths, in an automated suite is doing the highest-leverage automation there is.
