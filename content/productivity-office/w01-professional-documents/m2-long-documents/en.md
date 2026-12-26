---
id: m2-long-documents
lang: en
title: "Long documents: layout, contents and tables"
minutes: 150
outcomes:
  - "Set page size and add headers and footers with page numbers."
  - "Insert an automatic table of contents."
  - "Turn text into a clear table."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Driver safety policy for the Ministry inspection

The inspectors want our driver safety policy on A4 with page numbers and a contents page. The draft is just plain text. The vehicle checks are buried in a sentence; they should be a table drivers can read in a glance.

## Concept

**Page styles** control the paper: size (A4 is 210 x 297 mm and is the standard in Sierra Leone and most of the world; US Letter is slightly different), margins, header and footer. Set them once in **Format > Page Style**.

**Headers and footers** repeat on every page. Put **fields** in them, not typed numbers: **Insert > Field > Page Number** updates itself. A common footer is "Driver safety policy, version 1.0 | Page 3 of 8" (Page Count is also a field).

**Table of contents (TOC)**: **Insert > Table of Contents and Index > Table of Contents, Index or Bibliography**. Writer builds it from your Heading styles. After edits, right-click the TOC > **Update Index**. No headings, no TOC: this is why Mission 1 mattered.

**Tables** organise facts that have rows and columns. Rules for readable tables:
- A header row that says what each column holds; repeat it on every page for long tables (Table Properties > Text Flow).
- One fact per cell; no merged cells unless needed.
- Align numbers to the right.
- Short labels; no full sentences in cells when a word will do.

**Table > Convert > Text to Table** turns separated text into a table: choose the separator (here, commas and semicolons need tidying first; it is often quicker to insert a 3 x 4 table and type).

**Interactive:** A policy page. Eight sections and eight pages. Build the parts that look after themselves.

**Microsoft Office:** Layout > Size, Insert > Page Number, References > Table of Contents, Insert > Table.

## Watch it done

Mohamed sets **Format > Page Style > Page > Format: A4**, ticks **Footer > Footer on**, clicks into the footer, types "Driver safety policy, version 1.0 | Page " and inserts the Page Number field. He applies Heading 1 to the eight section titles, puts the cursor under the title and inserts the TOC. He deletes the long "Vehicle checks" sentence, inserts a 3-column, 4-row table and types the checks with a header row "Check | When | Who".

## Lab

1. Open `OFFICE/W01/driver-policy-raw.odt`.
2. Apply the Title style to the first line and Heading 1 to the eight section titles (Purpose to Breaches of this policy).
3. Set the page to A4 and add a footer with the page number field.
4. Insert a table of contents under the title.
5. Replace the "Vehicle checks" sentence with a three-column table (Check, When, Who) with a header row. Remove the instruction text.
6. Save as `OFFICE/W01/driver-policy.odt` and run `lil-check of-w01-m2`.

## Your variation

Change one section title, then update the TOC. Add "Page X of Y" using the Page Count field.

## Check

Answer the questions in this Mission's check.

## Workplace note

Policies, procedures, tenders and reports all need this layout. Being the person who can produce a clean A4 document with a contents page in minutes makes you valuable in any office.
