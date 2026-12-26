---
id: m1-unit-tests
lang: en
title: "Unit tests you trust"
minutes: 180
outcomes:
  - "Write and run unit tests with a real framework."
  - "Structure tests with arrange-act-assert and good names."
  - "Test edge cases and error paths, not just the happy path."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Stop testing by clicking

Your fee logic has grown and every change risks breaking it. Replace your hand-rolled `test.js` with a real test framework and write proper **unit tests** for the fee functions — including the edge cases and errors. Then a single command tells you, in a second, whether anything broke.

## Concept

A **unit test** checks one small piece (a function) in isolation. Use the built-in **Node test runner** (`node --test`) or **Vitest** (pairs well with Vite):

```bash
npm install -D vitest
```
```js
import { describe, it, expect } from "vitest";
import { deliveryFee } from "./fees.js";

describe("deliveryFee", () => {
  it("adds base and weight for a normal parcel", () => {
    expect(deliveryFee("Bo", 8)).toBe(90);        // arrange-act-assert
  });
  it("applies the urgent multiplier", () => {
    expect(deliveryFee("Bo", 8, true)).toBe(135);
  });
  it("rejects a negative weight", () => {
    expect(() => deliveryFee("Bo", -2)).toThrow(/negative/);
  });
});
```

Each test: **arrange** inputs, **act** (call the function), **assert** the result. Name tests by the behaviour ("rejects a negative weight"), not the function. Test the **edges**: zero, the boundary between weight bands, unknown city, bad input that should throw. Run with `npx vitest` (watch mode re-runs on save).

## Watch it done

Kojo adds Vitest, writes a `fees.test.js` with ~8 tests: normal, urgent, each weight band boundary, unknown-city default, and two error cases (`toThrow`). `npx vitest` → all green in under a second. He deliberately breaks a rule in `fees.js`; a test goes red and names exactly what failed. He fixes it; green again. He now changes code without fear.

## Lab

1. Add Vitest (or use `node --test`). Write `fees.test.js` covering: a normal parcel, an urgent one, both weight-band boundaries, the unknown-city default, and at least two error cases with `toThrow`.
2. Run the tests; make them all pass. Add a `"test"` script to `package.json`.
3. Break a rule on purpose, see the failing test's message, then fix it.
4. Commit the tests.

## Your variation

Add tests for your `report.js` data functions (day total, per-city count, heaviest) using a small fixed `parcels` array, asserting the exact expected numbers.

## Workplace note

"Is it tested?" is asked of every change in a professional codebase. Writing clear unit tests that cover the edges — and that fail loudly with a useful message — is what lets teams ship quickly without breaking what already worked.
