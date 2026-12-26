---
id: m2-api-edge-and-data
lang: en
title: "Edge cases, data and auth in APIs"
minutes: 180
outcomes:
  - "Test authentication and authorization paths."
  - "Test data-dependent and stateful behaviour."
  - "Keep API tests independent and repeatable."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** The dangerous API cases

The basic contract passes, but the dangerous bugs are in auth and data: can one customer read another's parcels via the API? Does a request without a token get in? Do tests pollute each other's data? Test the API's **security-relevant** and **stateful** behaviour — carefully and independently.

## Concept

Beyond the happy/error contract:

- **Authentication**: a protected endpoint **without** a valid token must return 401; with a valid token, 200. Test both.
- **Authorization** (the big one): customer A's token must **not** be able to read or change customer B's parcel — expect 403/404, never their data. This is the "broken access control" class; test it explicitly per protected resource.
- **Stateful behaviour**: create → read → update → read again; confirm each step's effect. Test idempotency where it is promised (PUT/PATCH applied twice gives the same result).
- **Data independence**: each test must set up and clean up its own data (fixtures) so tests pass in any order and do not leak state — a shared mutable database is a classic source of flaky API tests.

Handle secrets properly: tokens from environment/config, never hard-coded; never log them.

## Watch it done

Patrick logs in as customer A and tries `GET /parcels/<B's id>` — it returns B's parcel (a serious broken-access-control bug). He writes the test asserting 403, reports it, and keeps the (currently failing) test as the guard. He adds a no-token test (expects 401) and makes each test create and delete its own parcels so the suite is order-independent.

## Lab

1. Add auth tests: protected endpoints return 401 without a token and succeed with one.
2. Add an **authorization** test: customer A cannot read/modify customer B's parcel (expect 403/404). Report it as a bug if it leaks.
3. Add a stateful flow test (create → update → verify) and, where promised, an idempotency test.
4. Make every test independent (own setup/teardown); confirm the suite passes in a different order. Keep tokens in env. Commit.

## Your variation

Add a negative test for input the API should reject safely (an injection-looking string, an over-long field) and assert it is handled as data with no server error — ties to the security week.

## Workplace note

Auth and authorization tests catch the breaches that make headlines, and independent, repeatable tests are what make an API suite trustworthy in CI. A tester who automates "A cannot see B's data" per resource is guarding the most costly class of bug there is.
