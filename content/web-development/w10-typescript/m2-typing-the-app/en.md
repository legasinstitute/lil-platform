---
id: m2-typing-the-app
lang: en
title: "Typing the app end to end"
minutes: 180
outcomes:
  - "Type React components and their props."
  - "Share types between the front-end and back-end."
  - "Type API responses so the whole data flow is checked."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** One Parcel type, front to back

A parcel is described in three places — the database, the API, the React UI — and they drift. Define the `Parcel` type once and use it everywhere: typed React props, a typed API client, typed responses. Then a change to the shape of a parcel is a compile error in every place that needs updating, not a surprise in production.

## Concept

**Type React props** so a component cannot be misused:

```tsx
function ParcelRow({ parcel }: { parcel: Parcel }) {
  return <tr><td>{parcel.id}</td><td>{parcel.status}</td></tr>;
}
// <ParcelRow /> without a parcel, or with a wrong shape, is a compile error.
```

**Share types**: put `Parcel`, `City` etc. in a `types.ts` (or a shared package) imported by both the React app and the Node API, so both agree on the shape. **Type the API boundary**: give your fetch a typed return:

```ts
async function getParcels(): Promise<Parcel[]> {
  const res = await fetch("/parcels");
  if (!res.ok) throw new Error(String(res.status));
  return res.json() as Promise<Parcel[]>;   // (validate at runtime for real safety)
}
```

Now if the API changes a field name, the UI that uses the old name fails to compile. (For true safety at the boundary, validate the JSON at runtime with a schema library such as Zod — types alone trust the server.)

## Watch it done

Kojo moves `Parcel`/`City` into `types.ts`, imports it in both the API and the React app, and types `ParcelRow`, `ParcelList` and the API client. He renames `kg` to `weight_kg` in the type; the compiler lights up every file that used `kg` — a precise to-do list. He fixes them all and the app compiles. One shape, enforced everywhere.

## Lab

1. Create `types.ts` with `Parcel`, `City` and `Status`; import it in both front-end and back-end (share the file or a tiny local package).
2. Type your React components' props (`ParcelRow`, `ParcelList`, `Search`, `FeeForm`).
3. Type the API client functions' return values (`Promise<Parcel[]>`, `Promise<Parcel>`).
4. Make a small change to the `Parcel` type and use the compiler errors to update every affected file. Commit.

## Your variation

Add runtime validation at the fetch boundary with Zod: define a `ParcelSchema`, `parse` the JSON, and derive the TS type from the schema so types and runtime checks cannot drift.

## Workplace note

"Shared types across the stack" is a major reason teams choose TypeScript: a change to a data shape becomes a compiler-driven checklist instead of a production incident. Being able to set that up — and knowing types need runtime validation at the edges — is senior-flavoured thinking a junior can show early.
