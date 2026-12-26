---
id: m2-arrays-objects-loops
lang: en
title: "Arrays, objects, loops and conditions"
minutes: 150
outcomes:
  - "Store and process lists with arrays and array methods."
  - "Model records with objects and read their fields."
  - "Use conditions and iteration to compute results from data."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Totals from a day's parcels

Here is a day's parcels as data: each has a city, a weight and whether it is urgent. Write JS that computes useful numbers — total fees for the day, how many went to each city, and the heaviest parcel. This is the kind of processing every app does, and it is the step before showing it on screen.

## Concept

**Arrays** hold ordered lists: `const cities = ["Freetown","Bo","Kenema"];`. **Objects** hold named fields (a record):

```js
const parcel = { id: "KFL-1", city: "Bo", kg: 8, urgent: true };
parcel.city;        // "Bo"
```

An **array of objects** is how you hold many records: `const parcels = [ {..}, {..} ];`.

**Conditions** choose: `if (parcel.urgent) { ... } else { ... }`. **Loops** repeat: a `for...of` loop visits each item. But prefer **array methods**, which say what you mean:

```js
const total   = parcels.reduce((sum, p) => sum + deliveryFee(p.city, p.kg, p.urgent), 0);
const urgent  = parcels.filter(p => p.urgent);
const ids     = parcels.map(p => p.id);
```

`map` transforms each item, `filter` keeps some, `reduce` folds the list into one value. These three do most day-to-day data work.

## Watch it done

Kojo pastes a `parcels` array of six objects. `parcels.length` → 6. He computes the day's total with `reduce` and his `deliveryFee`, the urgent ones with `filter`, and a per-city count by looping and tallying into an object `{Freetown: 2, Bo: 3, ...}`. For the heaviest, he sorts a copy by `kg` descending and takes `[0]`. Every number matches a hand count of the six.

## Lab

1. In `report.js`, import or paste your `deliveryFee` and a `parcels` array of at least six objects (id, city, kg, urgent).
2. Compute: the day's total fees (`reduce`), the count per city (loop into an object), the urgent parcels (`filter`), and the heaviest parcel.
3. `console.log` each result with a label; run with Node and check against the data by hand.
4. Commit.

## Your variation

Add a function `parcelsOver(parcels, kg)` that returns only parcels heavier than a given weight, using `filter`. Log `parcelsOver(parcels, 5)`.

## Workplace note

`map`, `filter` and `reduce` are the vocabulary of real front-end and back-end code. A developer fluent in them writes short, clear data processing where others write tangled loops.
