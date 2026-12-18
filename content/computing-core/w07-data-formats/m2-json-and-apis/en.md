---
id: m2-json-and-apis
lang: en
title: "JSON and APIs"
minutes: 150
outcomes:
  - "Read, navigate and write JSON with Python's json module."
  - "Call a web API safely with urllib or requests: status codes, timeouts, tokens from the environment."
  - "Transform nested JSON into flat CSV rows."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Tracking status without logging in

The courier's API returns shipment tracking as JSON. Hawa wants a daily CSV: shipment, current status, last scan location, and how many hours since the last scan. Use the sample responses for now; the live API comes later with a proper token.

## Concept

**JSON** (JavaScript Object Notation) is the common format for APIs and configuration: objects `{}` with keys, arrays `[]`, strings, numbers, `true`/`false`, `null`. Python maps them to `dict`, `list`, `str`, `int`/`float`, `bool`, `None`.

```python
import json
data = json.loads(text)                      # str -> Python
with open("track-KFL-1042.json", encoding="utf-8") as f:
    data = json.load(f)
events = data["shipment"]["events"]          # navigate nested structure
last = max(events, key=lambda e: e["time"])
print(json.dumps(data, indent=2))            # Python -> pretty str
```

Use `.get()` for keys that may be missing: `data.get("eta")`.

**Calling an API**

```python
import json, os, urllib.request
token = os.environ["COURIER_TOKEN"]          # never in the code
req = urllib.request.Request(
    "https://api.courier.example/v2/shipments/KFL-1042",
    headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
with urllib.request.urlopen(req, timeout=10) as r:
    data = json.load(r)
```

Handle errors: `urllib.error.HTTPError` (check `e.code`: 401, 404, 429...), `URLError` (network), timeouts. Respect rate limits (Week 4). The `requests` library makes this shorter and is widely used.

**Flattening:** turn each shipment's nested events into one row with the fields you need; keep IDs so rows can be joined later.

**Time:** API times are usually ISO 8601 in UTC (`2027-04-06T14:05:00Z`). Parse with `datetime.fromisoformat` (Python 3.11+ accepts the `Z`), and compute ages with timezone-aware datetimes.

**Visual:** the linked view "JSON tree" shows a tracking response as a collapsible tree; click a value to see the Python expression that reaches it.

## Watch it done

Kwame loads the 50 sample responses from `api-samples/`, extracts `shipment.id`, the latest event's `status` and `location.city`, computes hours since the latest scan against a fixed "now" for repeatable testing, and writes `tracking.csv`. Two samples are error responses (`{"error": "not_found"}`); he counts and reports them instead of crashing.

## Lab

1. Write `CC/W07/tracking.py` that, run in `CC/W07`, reads every file in `api-samples/`, writes `tracking.csv` (shipment_id, status, last_city, last_scan_utc, hours_since_scan to one decimal; the last event is the one with the latest time) using `--now 2027-04-07T08:00:00Z` for repeatable results, and reports error files.
2. Add a `--live` mode that calls the practice API on your own computer (`lil-check api` serves the same samples on `http://127.0.0.1:8765`) using a token read from the `COURIER_TOKEN` environment variable, with a 10-second timeout and clear handling of 401 and 429.
3. Run `lil-check cc-w07-m2`.

## Your variation

A colleague puts the token directly in `tracking.py` "just for testing" and pushes it. List what must happen next, in order.

## Check

Answer the questions in this Mission's check.

## Workplace note

Most business integrations are JSON over HTTPS APIs. Professionals keep credentials out of code (environment variables, secret managers), set timeouts, handle errors and rate limits, and log what happened without logging the secrets.
