---
id: m2-a-company-template
lang: en
title: "A company template"
minutes: 150
outcomes:
  - "Create custom paragraph styles."
  - "Build a reusable letter template with header, footer and date field."
  - "Save and use a template."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Stop copying old letters

Everyone writes letters by copying an old one and typing over it. Half of them still have last year's dates and the wrong names. Make a proper KFL letter template so every letter starts clean and looks the same.

## Concept

A **template** (.ott in LibreOffice, .dotx in Word) is a starting document. Opening it creates a new, untitled copy, so the template itself is never overwritten.

**What goes in a company template:**
- **Custom styles** named for their purpose, for example **KFL Address** and **KFL Body**. Create them in the Styles deck (F11) > New Style from Selection, or right-click a style > New. Base KFL Body on Default Paragraph Style so it inherits sensible settings.
- **Header or footer** with the company name and address (22 Siaka Stevens Street, Freetown), set once.
- **Fields**: Insert > Field > Date inserts today's date automatically. Set it to update (not fixed) in the template.
- **Placeholders** for what changes: "[Recipient name]", "[Reference]", in a different colour so they are not forgotten.
- Page size A4 and margins set.

**Save as template**: File > Templates > Save as Template (and set as default if wanted), or File > Save As, type **ODF Text Document Template (.ott)**.

**Interactive:** KFL's letter template. Eleven people write letters at KFL and all of them look different. One file changes that.

**Microsoft Office:** File > Save As > Word Template (.dotx); styles and fields work the same.

## Watch it done

Mohamed starts a new document, sets A4, adds a header "KFL Freight and Logistics" and a footer with the address and phone. He types the address block, selects it and creates the style **KFL Address**; he does the same for **KFL Body**. He inserts a Date field, types placeholders in square brackets, and saves `kfl-letter.ott`. Opening it creates "Untitled 1": the template is safe.

## Lab

1. Create a new Writer document. Set A4.
2. Add a header or footer containing KFL's address (22 Siaka Stevens Street, Freetown).
3. Create at least two paragraph styles whose names start with KFL (for example KFL Address, KFL Body) and use them.
4. Insert a Date field and placeholders in square brackets.
5. Save as template `OFFICE/W05/kfl-letter.ott` and run `lil-check of-w05-m2`.

## Your variation

Open the template and write the week 1 letter from it. How long did it take compared with starting from blank?

## Check

Answer the questions in this Mission's check.

## Workplace note

Templates save every member of a team time on every document and protect the brand. Building them is a common task for office administrators and executive assistants.
