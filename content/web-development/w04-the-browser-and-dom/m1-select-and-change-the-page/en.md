---
id: m1-select-and-change-the-page
lang: en
title: "Selecting and changing the page"
minutes: 150
outcomes:
  - "Select elements with querySelector and read/change them."
  - "Create, update and remove nodes from the DOM."
  - "Link a script to a page and run it safely after load."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Make the page actually do something

Your pages are still static. Time to make them react. On the landing page, when the customer picks a city, show that city's delivery time below the form — updated live, from JavaScript. This is the **DOM**: the browser's live model of the page, which your code can read and change.

## Concept

The browser turns your HTML into the **DOM** (Document Object Model): a tree of nodes your JS can touch through the global `document`.

**Select** elements:

```js
const form = document.querySelector("#track-form");   // by CSS selector
const out  = document.querySelector("#result");
```

**Read/change** them:

```js
out.textContent = "Freetown: within 24 hours";   // set text (safe)
out.classList.add("highlight");                    // toggle a CSS class
const city = document.querySelector("#city").value; // read a form value
```

Use `textContent` to put in plain text (safe). Avoid `innerHTML` with untrusted text — it can inject markup (a security issue you will study in week 8).

**Load order**: put `<script src="app.js" defer></script>` in `<head>`; `defer` runs it after the HTML is parsed so your elements exist when the script runs.

## Watch it done

Kojo adds `<p id="result"></p>` under the form and `<script src="app.js" defer></script>`. In `app.js` he selects the city `<select>` and the result `<p>`, defines a `times` object (`{Freetown:"within 24 hours", ...}`), and sets `result.textContent = "Chosen city: " + select.value`. He reloads: changing the dropdown is not wired yet (events next module), but on load it shows the first city's text. The page is now driven by data.

## Lab

1. Add `app.js` with `defer` to your landing page and a `<p id="result">` under the track form.
2. In `app.js`, select the city select and the result paragraph; build a `times` object mapping each city to its delivery time.
3. On load, set the result text to the first city's time. Add a CSS class to style the result box.
4. Confirm in the browser; open the console (F12) and check for errors. Commit.

## Your variation

Build a small list in JS: create an `<li>` for each city with `document.createElement`, set its text, and `append` it into a `<ul id="city-list">`. Render the list entirely from the `times` object.

## Workplace note

Everything interactive on the web — every menu, filter, live total — is DOM manipulation underneath. Even when you use React later, knowing what it does for you (and how to debug it in DevTools) sets you apart.
