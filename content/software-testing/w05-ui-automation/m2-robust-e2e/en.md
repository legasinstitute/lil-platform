---
id: m2-robust-e2e
lang: en
title: "Robust, maintainable E2E tests"
minutes: 180
outcomes:
  - "Structure UI tests with the Page Object pattern."
  - "Manage test data and state for E2E."
  - "Diagnose failures with traces and screenshots."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Make the UI suite maintainable, not a liability

A pile of copy-pasted UI tests becomes unmaintainable — one UI change breaks fifty tests. Structure the suite with **page objects**, manage test data cleanly, and set up tracing so failures are easy to diagnose. UI tests only pay off if they are maintainable and trustworthy.

## Concept

**Page Object Model**: wrap each page/area in a class that exposes meaningful actions, so tests read like user intent and a UI change is fixed in one place:

```python
class TrackPage:
    def __init__(self, page): self.page = page
    def open(self): self.page.goto("/track")
    def track(self, id):
        self.page.get_by_label("Tracking number").fill(id)
        self.page.get_by_role("button", name="Track").click()
    def status(self): return self.page.get_by_test_id("status")
# test:
def test_track(page):
    t = TrackPage(page); t.open(); t.track("KFL-1")
    expect(t.status()).to_have_text("In transit")
```

**Test data/state**: start each test from a known state — seed via the API or a fixture, use a dedicated test account, and clean up. Don't let tests depend on each other. **Diagnosing failures**: enable **trace/screenshot/video on failure** so a CI failure shows exactly what happened (`--tracing=retain-on-failure`); open the trace viewer to step through. This is what turns a flaky, opaque suite into a trusted one.

## Watch it done

Patrick refactors the login/track tests behind `LoginPage`/`TrackPage` objects; a label change now needs a one-line fix, not fifty. He seeds parcels via the API before the track test and removes them after. He turns on retain-on-failure tracing; when a test fails in CI, the trace viewer shows the exact step and DOM — diagnosed in minutes.

## Lab

1. Refactor your UI tests to use **page objects** for each page/area; tests should read as user actions.
2. Manage test data/state: seed via the API or a fixture, use a test account, clean up; make tests independent.
3. Enable trace/screenshot on failure; cause a failure and use the trace viewer to diagnose it.
4. Commit.

## Your variation

Add a `data-testid` to one flaky element (in coordination with the dev code, or note the request) and switch its locator to `get_by_test_id`, documenting why a stable test id beats matching visible text for that element.

## Workplace note

Maintainable UI automation — page objects, clean test data, trace-on-failure — is the difference between a suite the team trusts and one they delete in frustration. A tester who builds UI tests that are easy to fix and easy to diagnose keeps the end-to-end safety net alive as the app changes.
