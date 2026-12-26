---
id: m1-types-that-catch-bugs
lang: en
title: "Types that catch bugs"
minutes: 180
outcomes:
  - "Add TypeScript and annotate values and functions."
  - "Model data with interfaces and unions."
  - "Read and fix type errors the compiler reports."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Let the compiler catch our mistakes

As the portal grows, little mistakes creep in — a typo'd field, a string where a number should be, a missing property. **TypeScript** catches these before the code ever runs. Port your fee logic and a parcel type to TypeScript and watch the compiler find bugs you did not know you had.

## Concept

**TypeScript** is JavaScript plus **types** checked at compile time. You annotate what things are; the compiler flags mismatches:

```ts
type City = "Freetown" | "Bo" | "Kenema" | "Lagos" | "Nairobi";  // a union
interface Parcel {            // the shape of a record
  id: string;
  city: City;
  kg: number;
  urgent?: boolean;           // ? = optional
  status: "received" | "in_transit" | "delivered";
}
function deliveryFee(city: City, kg: number, urgent = false): number {
  // ...
}
```

Now `deliveryFee("Bo", "8")` is a compile error (string where number expected), and `parcel.citi` (typo) is caught. **Unions** (`"a" | "b"`) model a fixed set of allowed values; **interfaces/types** model record shapes. Run the compiler with `tsc --noEmit` or let your editor show errors live. Vite supports TS out of the box (`.ts`/`.tsx`).

The point is not ceremony — it is that a whole class of bugs becomes impossible to commit.

## Watch it done

Kojo renames `fees.js` to `fees.ts`, adds the `City` union and `Parcel` interface, and types `deliveryFee`. The compiler immediately flags a call elsewhere that passed `kg` as a string from a form, and a place that used `parcel.weight` instead of `parcel.kg`. He fixes both. The code did not change behaviour — the types just surfaced two real bugs for free.

## Lab

1. Add TypeScript to your project (`npm install -D typescript`; `npx tsc --init`). Set `strict: true`.
2. Port `fees.ts`: add a `City` union, a `Parcel` interface, and full type annotations on the fee functions.
3. Run `npx tsc --noEmit`. Fix every error it reports — note at least one that was a real bug.
4. Commit.

## Your variation

Type your parcel-processing functions (`report.ts`): give them `Parcel[]` inputs and typed return values, and let the compiler verify your `map`/`filter`/`reduce` use the fields correctly.

## Workplace note

Most serious JavaScript codebases are now TypeScript. Being comfortable annotating functions, modelling data with interfaces and unions, and reading the compiler's errors is expected in the majority of front-end and Node roles — and it genuinely reduces bugs.
