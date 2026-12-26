---
id: m1-variables-types-functions
lang: en
title: "Variables, types and functions"
minutes: 150
outcomes:
  - "Declare variables with const/let and use core types."
  - "Write pure functions that take input and return output."
  - "Run JavaScript in the browser console and in a file."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** The fee rules, in code

KFL charges a delivery fee from a few rules (base fee by city, a weight surcharge, an urgent multiplier). Right now staff work it out by hand and get it wrong. Write the fee logic in **JavaScript** as clean functions. No web page yet — just correct logic you can test. This becomes the brain of the fee calculator you ship this week.

## Concept

**JavaScript (JS)** makes pages do things. Today, plain logic.

**Variables** hold values. Use `const` by default (cannot be reassigned); `let` only when a value must change. Never `var`.

```js
const baseFee = 50;
let total = 0;
```

**Types** you will use constantly: `number` (`50`, `12.5`), `string` (`"Freetown"`), `boolean` (`true`/`false`), `null`/`undefined`, plus arrays and objects (next module). `typeof x` tells you the type.

**Functions** take inputs and return an output. Prefer **pure** functions — same input, same output, no side effects — because they are easy to test:

```js
function cityFee(city) {
  const table = { "Freetown": 50, "Bo": 70, "Kenema": 80 };
  return table[city] ?? 100;   // ?? = "if left side is null/undefined, use the right"
}
```

Run JS two ways: paste into the browser **console** (F12 > Console) for quick tries, or put it in a `.js` file and run it with **Node** (`node fee.js`) — you installed Node in setup.

## Watch it done

Kojo opens the console and types `2 + 2`, then `typeof "KFL"`, then defines `cityFee` and calls `cityFee("Bo")` → `70`, `cityFee("Lagos")` → `100` (the `??` default). He moves it into `fee.js`, adds `console.log(cityFee("Freetown"))`, and runs `node fee.js` → `50`. Same logic, two places to run it.

## Lab

1. Create `fee.js`. Write `cityFee(city)` returning the base fee, with a sensible default for unknown cities.
2. Write `weightSurcharge(kg)` — e.g. 0 up to 5kg, then 20 per extra 5kg (your call; write the rule down).
3. Write `deliveryFee(city, kg)` that adds them and returns the total.
4. `console.log` a few calls and run with `node fee.js`. Check the numbers by hand.
5. Commit `fee.js`.

## Your variation

Add an `urgent` boolean parameter to `deliveryFee`; when true, multiply the total by 1.5. Confirm `deliveryFee("Bo", 8, true)` gives what you expect.

## Workplace note

Most bugs are logic bugs, not fancy ones. A developer who writes small, pure functions and checks them with real numbers before touching the UI is the one whose features actually work.
