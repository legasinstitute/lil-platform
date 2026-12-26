---
id: m1-components-and-jsx
lang: en
title: "Components and JSX"
minutes: 180
outcomes:
  - "Create and start a React project with Vite."
  - "Write components that return JSX and compose them."
  - "Render a list from data with keys."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Rebuild the front-end in React

The portal front-end is growing, and hand-managing the DOM is getting painful. We use **React** — the library most web jobs ask for. Start a React project and rebuild the services section and parcel list as **components**. You already understand "state → render"; React does that render for you, efficiently.

## Concept

**React** builds UIs from **components**: functions that return markup written as **JSX** (HTML-like syntax inside JS). Start a project with **Vite**:

```bash
npm create vite@latest kfl-web -- --template react
cd kfl-web && npm install && npm run dev
```

A component:

```jsx
function ServiceCard({ title, text }) {   // props come in as an object
  return (
    <article className="card">
      <h3>{title}</h3>
      <p>{text}</p>
    </article>
  );
}
```

`className` (not `class`), `{expression}` to drop JS values into markup, one returned root element. **Compose** components by using them like tags: `<ServiceCard title="Track" text="..." />`. Render a **list** with `map`, giving each item a stable `key`:

```jsx
{services.map(s => <ServiceCard key={s.id} title={s.title} text={s.text} />)}
```

## Watch it done

Kojo scaffolds with Vite, deletes the demo content in `App.jsx`, and writes a `ServiceCard` component. In `App` he holds a `services` array and renders the grid with `.map` and `key`. `npm run dev` gives a live-reloading page at `localhost:5173`; he edits text and the browser updates instantly. Four cards, from data, in idiomatic React.

## Lab

1. Scaffold `kfl-web` with Vite's React template; run the dev server.
2. Write a `ServiceCard` component taking `title` and `text` props.
3. In `App`, hold a `services` array and render the grid with `.map` and a `key`. Bring your brand CSS in.
4. Add a `Header` and `Footer` component and compose them in `App`. Commit the project (add a `.gitignore` for `node_modules`).

## Your variation

Make a `ParcelRow` component and render your `parcels.json` data as a list of rows in a new section, each with a `key` of the parcel id.

## Workplace note

React fluency is on the majority of front-end job adverts. Starting a project with Vite, writing small components, and rendering lists with keys are the first things a team will expect you to do without looking anything up.
