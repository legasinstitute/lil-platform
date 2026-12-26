---
id: m2-events-and-fetch
lang: en
title: "Events and fetching data"
minutes: 150
outcomes:
  - "Respond to user actions with event listeners."
  - "Fetch JSON over the network and handle success and failure."
  - "Update the page from fetched data without a reload."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Live parcel lookup

Now make it interactive for real: when a customer submits the track form, look the parcel up in a data file and show its status — without reloading the page. If the number is unknown or the network fails, say so clearly. This is the pattern behind every modern web app: **event → fetch → update**.

## Concept

**Events** are things that happen (click, submit, input). You react with a listener:

```js
form.addEventListener("submit", (e) => {
  e.preventDefault();          // stop the browser reloading/navigating
  lookUp(input.value.trim());
});
```

**Fetch** gets data over the network and returns a **promise** (a value that arrives later). Use `async/await`:

```js
async function lookUp(id) {
  try {
    const res = await fetch("parcels.json");
    if (!res.ok) throw new Error("network " + res.status);
    const parcels = await res.json();
    const p = parcels.find(x => x.id === id);
    result.textContent = p ? `${p.id}: ${p.status}` : "No parcel with that number.";
  } catch (err) {
    result.textContent = "Could not look up right now. Try again.";
  }
}
```

Always handle **both paths**: found/not-found, and success/failure. A real app's network *will* sometimes fail; code that ignores that breaks in front of customers.

## Watch it done

Kojo saves a `parcels.json` (an array of `{id, city, status}`). He wires the form's `submit` with `preventDefault`, reads the tracking number, `await`s the fetch, parses JSON, and `find`s the parcel. Known number → status shown. Unknown → "No parcel with that number." He throttles the network to Offline in DevTools and submits: the `catch` shows the friendly message instead of a broken page.

## Lab

1. Create `parcels.json` with several `{id, city, status}` records.
2. Wire the track form's `submit`: `preventDefault`, read and trim the number, call an `async` lookup.
3. In the lookup, `fetch` the JSON, check `res.ok`, parse, `find` the parcel, and show status or a not-found message. Wrap it in `try/catch` for network failure.
4. Test: a known number, an unknown number, and (DevTools > Network > Offline) a failure. Commit.

## Your variation

While the fetch is in flight, show "Looking up…" in the result, and replace it when the answer arrives. (Set the text before `await`, overwrite after.)

## Workplace note

`event → async fetch → update the DOM, handling errors` is the single most common pattern in front-end work. Juniors who handle the sad paths — not found, offline, slow — write apps that survive contact with real users.
