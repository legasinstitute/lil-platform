---
id: m2-testing-the-app
lang: en
title: "Testing the API and the UI"
minutes: 180
outcomes:
  - "Test API endpoints end to end."
  - "Test a React component's behaviour."
  - "Run a browser end-to-end test with Playwright."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Test the whole thing, not just the maths

Unit tests cover the fee logic, but does the *API* return the right thing, does the *search box* show a result, does *login* actually work in a browser? Add three layers: an API test, a React component test, and one Playwright **end-to-end** test that drives a real browser through a key flow.

## Concept

Three useful layers, each a different confidence:

- **API tests** hit your endpoints and assert status + body. Use Vitest + **supertest**:
  ```js
  const res = await request(app).get("/parcels");
  expect(res.status).toBe(200);
  expect(res.body.length).toBeGreaterThan(0);
  ```
- **Component tests** render a React component and assert what the user sees/does. Use Vitest + **React Testing Library**: render `<Search />`, type a number, submit, assert the result text appears. Test *behaviour the user experiences*, not internals.
- **End-to-end (E2E) tests** drive a real browser through a whole flow. Use **Playwright**:
  ```js
  await page.goto("/track");
  await page.getByLabel("Tracking number").fill("KFL-1");
  await page.getByRole("button", { name: "Track" }).click();
  await expect(page.getByText(/in transit|delivered/)).toBeVisible();
  ```

Lots of fast unit tests, some API/component tests, a few slow E2E tests on the critical flows (the "test pyramid").

## Watch it done

Kojo writes a supertest check that `GET /parcels` is 200 with items and `POST` with a bad body is 400. He renders `<Search />` with Testing Library, types and submits, and asserts the status text shows. Then one Playwright test: open the portal, log in, see "my parcels". `npx playwright test` opens a headless browser and it passes. Three layers, each catching a different kind of break.

## Lab

1. Add an API test (Vitest + supertest): `GET /parcels` returns 200 + items; an invalid `POST` returns 400.
2. Add a component test (React Testing Library): rendering your search, submitting a known id shows its status; an unknown id shows not-found.
3. Add one Playwright E2E test for a critical flow (track a parcel, or log in). Install browsers with `npx playwright install`.
4. Put all tests behind `npm test`. Commit.

## Your variation

Add an E2E test for the sad path: logging in with a wrong password shows an error and does not reach the portal.

## Workplace note

Teams trust a change when the API, the components and the critical user journeys all have tests that run on every commit. A junior who can add a supertest check, a Testing Library test and a Playwright flow covers the three layers most products actually rely on.
