---
id: m3-fee-calculator-project
lang: en
title: "Robust logic (project: the fee calculator)"
minutes: 180
outcomes:
  - "Validate inputs and fail with clear messages, not crashes."
  - "Split code into small modules and import between them."
  - "Ship a tested command-line fee calculator."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Make the fee logic bullet-proof — ship it as a tool

Finance will rely on this. Turn your fee logic into a small, robust **fee calculator** staff can run: it takes a city, weight and urgent flag, validates them, and prints the fee — or a clear error if the input is wrong (negative weight, unknown city, missing values). Split it into modules and write a few automated checks so you *know* it is right. This is your third portfolio project.

## Concept

**Validation**: never trust input. Check types and ranges, and **throw** a clear error for bad input:

```js
export function deliveryFee(city, kg, urgent = false) {
  if (typeof kg !== "number" || Number.isNaN(kg)) throw new Error("weight must be a number");
  if (kg < 0) throw new Error("weight cannot be negative");
  // ...rules...
}
```

**Modules**: split code so each file has one job. Export from one, import in another (Node ES modules):

```js
// fees.js
export function deliveryFee(...) { ... }
// main.js
import { deliveryFee } from "./fees.js";
```

**Catch** errors where you use the function so the tool prints a message instead of a stack trace:

```js
try { console.log(deliveryFee(city, kg, urgent)); }
catch (e) { console.error("Could not calculate:", e.message); }
```

**Automated checks**: a tiny `test.js` that calls the function with known inputs and throws if the answer is wrong beats clicking around by hand. (Real test frameworks come in week 9 — today, a hand-rolled check is enough.)

## Watch it done

Kojo splits `fees.js` (pure, validated logic) from `main.js` (reads three command-line arguments, calls the function in a `try/catch`, prints the fee or a friendly error). `node main.js Bo 8 urgent` → `Fee: 135`. `node main.js Bo -2` → `Could not calculate: weight cannot be negative` — no crash. His `test.js` asserts five known cases and prints `ALL PASS`.

## Lab

1. Make `fees.js` exporting a validated `deliveryFee` (reject non-numbers, negatives, unknown cities with clear messages).
2. Make `main.js` that reads city/weight/urgent from `process.argv`, calls it in `try/catch`, and prints the fee or the error message.
3. Make `test.js` with at least five assertions (normal, urgent, heavy, unknown city, negative weight → expect error). Run it; make it say ALL PASS.
4. Commit all three. Write a one-line README showing how to run it.

## Your variation

Add a `--json` mode to `main.js` that prints the result as JSON (`{"city":"Bo","kg":8,"fee":135}`) so another program could use it. (Hint: you learn to consume JSON like this in week 4.)

## Workplace note

Input validation and small modules are the difference between a script and a tool someone can rely on. "It never crashes, it tells you what went wrong, and there are tests" is what makes a junior's code trusted with real money.
