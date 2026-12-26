---
id: m2-state-props-and-forms
lang: en
title: "State, props and forms"
minutes: 180
outcomes:
  - "Hold changing data with the useState hook."
  - "Lift state up and pass data down through props."
  - "Build a controlled form and fetch data in an effect."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Make the React app interactive

Components that only show fixed data are not enough. Add the track-a-parcel search in React: a controlled input, a button, and a results area that updates from fetched data — all with React **state**, not manual DOM poking. This is where React earns its place.

## Concept

**State** is data that changes over time and should redraw the UI. The `useState` hook:

```jsx
import { useState } from "react";
function Search() {
  const [query, setQuery] = useState("");          // [value, setter]
  const [result, setResult] = useState(null);
  return (
    <form onSubmit={e => { e.preventDefault(); find(query, setResult); }}>
      <input value={query} onChange={e => setQuery(e.target.value)} />
      <button>Track</button>
      {result && <p>{result}</p>}
    </form>
  );
}
```

A **controlled input** keeps its value in state (`value={query}` + `onChange`). When you call a setter, React re-renders the component with the new value — the automatic "render" you built by hand last week.

**Fetching**: load data when a component appears with the `useEffect` hook (`useEffect(() => { ...fetch... }, [])` — the empty array means "once, on mount"). **Lift state up**: when two components need the same data, hold it in their common parent and pass it down as props.

## Watch it done

Kojo builds `Search` with `query` and `result` state. Typing updates `query` (controlled). Submit calls an async `find` that fetches `parcels.json`, finds the parcel, and `setResult` to its status or a not-found message. He also loads the full parcel list in `App` with `useEffect` on mount and passes it to a `ParcelList` child as a prop. State changes; UI follows; he never calls `querySelector`.

## Lab

1. Add a `Search` component: controlled input, submit handler, `result` state, async fetch + find, show status or not-found.
2. In `App`, load `parcels.json` once with `useEffect`; store in state; pass to a `ParcelList` component as a prop.
3. Show a "Loading…" state while the initial fetch is in flight, and an error state if it fails.
4. Commit.

## Your variation

Add a city filter `<select>` controlled by state in `App`, and pass both the parcels and the chosen city to `ParcelList` so it renders the filtered list.

## Workplace note

`useState`, controlled forms, `useEffect` for data, and lifting state up are the day-one React skills every team uses. Get these solid and most React code you meet will read naturally.
