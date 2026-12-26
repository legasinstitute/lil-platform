---
id: m3-react-portal-project
lang: en
title: "Project: the portal front-end in React"
minutes: 240
outcomes:
  - "Structure a multi-component React app with shared state."
  - "Add client-side routing between pages."
  - "Ship a deployed React front-end."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Ship the portal front-end

Bring it together into the real **KFL portal front-end**: a home page, a track page (your search), and a prices page (the fee calculator from week 3, now with a React form). Add navigation between them, keep shared state sensibly, make it look good, and deploy it. This is a major portfolio piece: a multi-page React app, live on the web.

## Concept

A small React app is a tree of components with **routing** between views. The common library is **React Router**:

```bash
npm install react-router-dom
```

```jsx
<BrowserRouter>
  <NavBar />
  <Routes>
    <Route path="/" element={<Home />} />
    <Route path="/track" element={<Track parcels={parcels} />} />
    <Route path="/prices" element={<Prices />} />
  </Routes>
</BrowserRouter>
```

Keep **shared data** (the parcel list) in `App` and pass it to routes that need it; keep **page-local data** (a form's current value) inside that page. Split UI into small components (`NavBar`, `ServiceCard`, `ParcelList`, `FeeForm`). Build for production with `npm run build`; deploy the static output to GitHub Pages, Netlify or Cloudflare Pages (free tiers).

## Watch it done

Kojo adds React Router, a `NavBar` with links, and three routes. `Home` shows the hero and services; `Track` holds the search; `Prices` renders a `FeeForm` that calls his week-3 fee logic and shows the result live as the user types. He lifts the parcel list to `App`. `npm run build` produces `dist/`; he deploys it and clicks through the live site on his phone.

## Lab

1. Add React Router and a `NavBar`; create `Home`, `Track` and `Prices` pages as components with routes.
2. Reuse/port your fee logic into a `FeeForm` on the Prices page (controlled inputs, live result).
3. Hold the parcel list in `App`; pass to `Track`. Keep each page's own form state local.
4. Polish the styling and responsiveness. `npm run build`, then deploy to a free host.
5. Commit everything; put the live URL in your README.

## Your variation

Add a "Not found" route (`path="*"`) with a friendly 404 page and a link home — the mark of a finished app.

## Workplace note

A deployed, multi-page React app with routing, shared state and a clean component tree is exactly the kind of project that gets a junior shortlisted. "Here is the code, and here is the live site" is the strongest thing you can say.
