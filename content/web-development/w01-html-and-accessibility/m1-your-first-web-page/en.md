---
id: m1-your-first-web-page
lang: en
title: "Your first web page"
minutes: 150
outcomes:
  - "Write a valid HTML5 document with semantic structure."
  - "Use headings, paragraphs, lists, links and images correctly."
  - "Open your page in a browser and read it in the view-source."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai, Web Engineering Lead (Accra)
**Subject:** Day one — build me a real page

Welcome to the team. We are building KFL's customer portal from scratch, and you are going to build the very first page today. No frameworks, no tools — just HTML, the language every web page is made of. Build a simple "About KFL deliveries" page: what we do, the areas we serve, and how to reach us. Make it a *real* HTML document that a browser is happy with.

## Concept

A web page is a text file of **HTML** (HyperText Markup Language). HTML uses **tags** to mark what each piece of text *is* — a heading, a paragraph, a list — and the browser decides how to show it.

Every page starts the same way:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>About KFL Deliveries</title>
</head>
<body>
  <!-- your content goes here -->
</body>
</html>
```

**Semantic tags** say what content *means*, not how it looks: `<h1>` to `<h6>` for headings (one `<h1>` per page, never skip a level), `<p>` for paragraphs, `<ul>`/`<ol>`/`<li>` for lists, `<a href="...">` for links, `<img src="..." alt="...">` for images (the `alt` describes the image for people who cannot see it and for search engines). Group the page with `<header>`, `<main>`, `<footer>`, `<nav>`, `<section>`.

Tags usually come in pairs: `<p>text</p>`. A few are self-closing: `<img>`, `<br>`, `<meta>`.

## Watch it done

Kojo writes the skeleton above, then inside `<body>`: a `<header>` with `<h1>KFL Deliveries</h1>`, a `<main>` with a `<section>` ("What we do") holding two `<p>` paragraphs, a second `<section>` ("Where we deliver") with a `<ul>` of four cities, and a `<footer>` with a `<p>` and an email `<a href="mailto:help@kfl.example">`. He saves it as `index.html`, double-clicks it, and it opens in Firefox. He presses **Ctrl+U** to see the source the browser received — exactly what he wrote.

## Lab

1. Make a folder `kfl-portal/` and inside it `index.html`. (This folder becomes your whole project — put it under Git today: `git init`.)
2. Build the About page: the full document skeleton, a header with one `<h1>`, at least three sections with headings and paragraphs, one list, one image with real `alt` text, and a footer with a contact link.
3. Open it in your browser. Fix anything that looks wrong by reading your tags.
4. Commit: `git add -A && git commit -m "About page"`.

## Your variation

Add a `<nav>` at the top with links to each section using `#id` anchors (give each `<section>` an `id`). Clicking a link should jump to that section.

## Workplace note

Every web developer, however senior, writes HTML. A page built from correct semantic tags is easier to style, to make accessible, and to rank in search — and it is the first thing an interviewer will look at in your code.
