---
id: m1-search-like-a-professional
lang: en
title: "Search like a professional"
minutes: 150
outcomes:
  - "Turn a vague question into precise search terms."
  - "Use search operators to narrow results to official and recent sources."
  - "Prefer primary sources and record where every fact came from."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Before we sign with the new tyre supplier

A company called "Atlantic Tyre & Parts" has offered us a contract. Before I sign, I need three things by tomorrow: their official website, proof that the company is registered, and whether there are public complaints about them. Send me what you find with a link for every fact, not just "I googled it".

## Concept

**A search engine matches words, not meaning.** It finds pages that contain your words and ranks them by its own rules, which include advertising. The first result is not the most true; it is the most matched, the most linked, or the most paid for.

**Turn a question into keywords.** "Is this tyre company real and safe to work with?" becomes three searches: `"Atlantic Tyre & Parts"`, `"Atlantic Tyre & Parts" registration`, `"Atlantic Tyre & Parts" complaint OR scam OR fraud`.

**Operators** give you control. These work in Google and Bing, and most work in DuckDuckGo:

| Operator | Example | What it does |
|---|---|---|
| `" "` | `"Atlantic Tyre & Parts"` | Exact phrase only |
| `-` | `jaguar -car` | Removes a word |
| `OR` | `complaint OR scam` | Either word (capital letters) |
| `site:` | `site:gov.sl customs` | Only pages from that site or domain |
| `filetype:` | `filetype:pdf vehicle import duty` | Only that file type, often official reports and forms |
| `before:` / `after:` | `after:2026-06-01` | Pages dated before or after (Google) |

**Primary and secondary sources.** A **primary source** is the original: the company's own register entry, the law itself, the government notice, the original study. A **secondary source** talks about it: a news story, a blog, a forum post. Use secondary sources to find the primary one, then cite the primary one.

**Ads and look-alikes.** Results marked *Sponsored* or *Ad* are paid. Criminals buy ads and register look-alike addresses (`atlantictyre-parts.com` instead of `atlantictyre.com`) to catch people searching for real companies. Read the address before you click.

**Keep a research log.** For every fact, write the claim, the link, the date you read it, and who published it. If you cannot show where a fact came from, your manager cannot rely on it.

**Visual:** the step-through "Same question, four searches" shows the results page change as each operator is added, from 2 million vague results to 6 relevant ones.

## Watch it done

Mariama checks a fuel supplier she already knows, to show the method:

1. `"Lumley Fuel Services"` (exact phrase) finds the company site and two news stories. She notes the official address from the site footer, not from an ad.
2. To find the registration, she searches for the official business registry for her country, opens the registry's own website, and searches the company name there. The registry page is the primary source; she copies its link and the registration number.
3. `"Lumley Fuel Services" complaint OR fraud OR scam` finds one forum post. She notes it as an unconfirmed secondary source and does not repeat it as fact.
4. She writes a five-line log: claim, link, date read, publisher, primary or secondary.

## Lab

Your Lab Kit opens a research log template at `Documents/LIL/W03/research-log.csv` with the columns: claim, link, date read, publisher, primary or secondary.

Choose a real company in your city that you could buy from (a bank, a phone company, a supermarket). Do not use a person.

1. Find its official website. Record how you know it is the official one (for example, the same address is listed on the company register or on its verified social media page).
2. Find a primary source that shows it is a registered business, or record that your country's registry is not searchable online and what you would do instead.
3. Use `site:` to find one official document about the company or its sector on a government website.
4. Use `filetype:pdf` to find one report or annual report about the company or its sector.
5. Search for complaints with `OR`, and record what you found as primary or secondary.
6. Write a 5-line summary for Mariama: what is confirmed, what is not, and your recommendation.
7. Run `lil-check w03-m1` (it checks your log has at least 6 rows and every row has a link and a date).

## Your variation

A colleague searched `tyre supplier freetown` and clicked the first result, marked *Sponsored*, which asked for a 30% deposit by mobile money. Write him three sentences on how he should have searched and what he should check before paying anything.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: run supplier due diligence on a real company you could buy from — official site, proof of registration, and a search for complaints — and deliver Mariama a sourced recommendation with a research log she could hand an auditor.

## Workplace note

Procurement, compliance and finance teams call this **due diligence** (or "know your supplier"), and in many companies it is mandatory before a new supplier is paid. It comes down to three questions you must be able to answer with evidence: **does the company exist as it claims, is it safe to work with, and can it deliver?** Document every check — the log you built is exactly the evidence an auditor asks for. One fraud this prevents is **bank-detail switching**: a criminal poses as a known supplier and asks you to update their bank details, so your next real payment goes to them — which is why payment details are verified through a channel you already trust, never from the email that requested the change. Never put confidential company details (contract values, customer names) into a search box or a public AI chat: what you type may be stored by the provider.
