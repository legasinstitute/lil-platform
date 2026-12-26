---
id: m1-static-sites
lang: en
title: "Docs-as-code: Markdown, static site generators and git"
minutes: 150
outcomes:
  - "Build a docs site with a static site generator."
  - "Manage docs in version control."
  - "Publish documentation as a website."
kit: "lil-technical-writing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Nenneh Jalloh
**Subject:** Turn Markdown into a real docs site

Modern docs are built, versioned and published like code. Learn docs-as-code in practice: turning Markdown into a documentation website with a static site generator (like MkDocs), managing docs in git, and publishing them, so your writing becomes a real, maintainable docs site.

## Concept

**Docs-as-code** (introduced in W1.2) is the modern workflow: docs are written in **Markdown**, kept in **git** (versioned, reviewable, like code), and **built** into a documentation **website** by a **static site generator (SSG)** — e.g. **MkDocs** (simple, popular for docs; MkDocs + the Material theme is a common, powerful, free combo), or Docusaurus/others. The SSG takes your Markdown files plus a config (navigation, theme) and generates a clean, searchable, navigable HTML site. You learn to: set up an SSG (e.g. `mkdocs`), organise your Markdown docs, configure **navigation** (the site's structure/menu), **preview** locally (a live local server), and **build/publish** the site (generate the HTML; publish to a host — e.g. GitHub Pages — free). This is how real documentation is produced and maintained: a docs site built from Markdown in git, that can be versioned, reviewed, and rebuilt/republished whenever docs change. You build a documentation website from Markdown with a static site generator and publish it — turning your writing into a real, maintainable docs site.

## Watch it done

Nenneh points MkDocs at a folder of Markdown files and a config, and it builds a clean, searchable docs website with a navigation menu. She previews it locally, then publishes it free to GitHub Pages. 'This is how real docs are made — docs-as-code,' she says. 'Markdown in git, built into a site by a generator, versioned and reviewed like code. Write Markdown, configure the navigation, build, publish. Your writing becomes a real, maintainable docs site — the way the industry actually does it.'

## Lab

1. Build a documentation site from Markdown with a static site generator (e.g. MkDocs).
2. Organise the docs and configure navigation; preview locally.
3. Manage the docs in git and publish the site (e.g. to a free host).
4. Commit the docs site (source + config) and a note on the docs-as-code workflow.

## Your variation

Explain the docs-as-code workflow (Markdown -> git -> SSG -> published site) and its advantages.

## Workplace note

Docs-as-code in practice — Markdown in git, built into a published docs website by a static site generator like MkDocs — is how modern documentation is produced and maintained. Turning writing into a versioned, reviewable, rebuildable docs site is the standard professional workflow and a practical, in-demand skill.
