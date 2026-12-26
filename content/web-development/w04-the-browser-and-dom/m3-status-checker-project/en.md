---
id: m3-status-checker-project
lang: en
title: "Project: the parcel status checker"
minutes: 180
outcomes:
  - "Combine events, fetch, DOM and state into one small app."
  - "Render a list and a filter from data."
  - "Ship a standalone interactive app."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** A standalone status checker we can embed anywhere

Package what you have learned into a self-contained **Parcel Status Checker**: a search box to look up one parcel, a live list of recent parcels, and a filter by city or status. It reads from `parcels.json`, updates instantly, and handles empty/failed states. This is your fourth portfolio project — a real interactive app, no framework.

## Concept

A small app is **state + render + events**:

- **State**: the data in memory — the full parcel list, and the current filter/search.
- **Render**: one function that draws the current state into the DOM. Call it whenever state changes.
- **Events**: user actions update the state, then call render.

```js
let state = { parcels: [], query: "", city: "all" };
function render() {
  const rows = state.parcels
    .filter(p => state.city === "all" || p.city === state.city)
    .filter(p => p.id.includes(state.query));
  list.replaceChildren(...rows.map(toRow));   // rebuild the list from state
  empty.hidden = rows.length > 0;
}
```

This "state in, DOM out" idea is exactly what React will automate next week — build it by hand once so you understand what the framework does.

## Watch it done

Kojo loads `parcels.json` into `state.parcels` on start and calls `render()`. The search box's `input` event sets `state.query` and re-renders; the city `<select>`'s `change` sets `state.city` and re-renders. Each parcel becomes a row element. When the filter matches nothing, a "No parcels match" message shows. He never touches the DOM except inside `render()` — one source of truth.

## Lab

1. New folder `status-checker/` (its own repo or a subfolder): `index.html`, `styles.css`, `app.js`, `parcels.json`.
2. Hold `state`; load parcels on start; write one `render()` that draws the filtered list and toggles an empty message.
3. Wire a search box (`input`) and a city filter (`select` `change`) to update state and re-render.
4. Handle load failure with a visible message. Make it look decent (reuse your brand CSS).
5. Commit and publish on GitHub Pages. Try: search, filter, no-match, and offline.

## Your variation

Add a status filter too (e.g. "in transit" / "delivered"), combined with the city filter, all driven through the same `state` and `render()`.

## Workplace note

Being able to build "state → render → events" from scratch means React (and every other framework) will make sense instead of feeling like magic. This checker is also a perfect, self-contained thing to demo in an interview.
