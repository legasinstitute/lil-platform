---
id: m1-playwright-basics
lang: en
title: "Playwright basics"
minutes: 180
outcomes:
  - "Drive a browser to test a web app end to end."
  - "Locate elements and assert on the page robustly."
  - "Handle waits without flakiness."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Automate the critical user journeys

Manually clicking through login and track before every release is slow and gets skipped. Automate the portal's critical journeys with **Playwright** — a real browser driven by code — so they run in CI on every change. Start with the login and track flows.

## Concept

**Playwright** drives Chromium/Firefox/WebKit from Python. Install, then `playwright install` to get the browsers. A test opens a page, interacts, and asserts:

```python
from playwright.sync_api import sync_playwright, expect

def test_track_a_parcel(page):
    page.goto("http://localhost:5173/track")
    page.get_by_label("Tracking number").fill("KFL-1")
    page.get_by_role("button", name="Track").click()
    expect(page.get_by_text("In transit")).to_be_visible()
```

**Locate robustly**: prefer user-facing locators — `get_by_role`, `get_by_label`, `get_by_text` — over brittle CSS/XPath, because they match how users (and accessibility tools) see the page and survive restyling. **Waiting**: Playwright **auto-waits** for elements to be actionable and `expect(...)` **retries** until the assertion passes or times out — so you almost never write manual sleeps. Flaky UI tests usually come from manual `sleep()` and bad locators; Playwright's auto-waiting and role locators avoid both. Run headed (`--headed`) while writing, headless in CI.

## Watch it done

Patrick writes the login and track tests using role/label locators and `expect` assertions. He runs them headed to watch the browser click through, then headless. A test is red because the status text differs from the design — a real mismatch, which he reports. He uses Playwright's **codegen** (`playwright codegen`) to bootstrap a flow, then cleans up the locators by hand.

## Lab

1. Set up Playwright (`playwright install`). Write tests for two critical journeys (login, and track-a-parcel), using `get_by_role`/`get_by_label`/`get_by_text` and `expect` assertions.
2. Run headed to watch them, then headless. Fix flakiness by using auto-waiting `expect` instead of sleeps and robust locators.
3. Report any real mismatch as a bug. Commit.

## Your variation

Use `playwright codegen` to record a third flow (e.g. viewing a parcel's details), then refactor the generated code to use role/label locators and meaningful assertions.

## Workplace note

UI automation of the critical journeys catches the breaks users would feel — a broken login, a dead button — before they ship. A tester who writes robust, non-flaky Playwright tests with user-facing locators and auto-waiting is building the end-to-end safety net every web team wants.
