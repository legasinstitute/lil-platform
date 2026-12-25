---
id: m2-documents-that-look-professional
lang: en
title: "Documents that look professional"
minutes: 150
outcomes:
  - "Build a document with styles, headings and an automatic table of contents."
  - "Use tables, page numbers, headers and footers correctly."
  - "Export to PDF and know when to send PDF or an editable file."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Driver handbook

The driver handbook is a 14-page Word file where every heading was made bold by hand, the page numbers are typed, and the contents page is wrong. Please rebuild it properly so anyone can update it, then send me a PDF for printing and the editable file for the shared drive.

## Concept

**Styles, not hand formatting.** A **style** is a named set of formatting: Heading 1, Heading 2, Body text. Apply styles and the document knows its own structure:

- change the Heading 1 style once and every chapter heading changes;
- the **table of contents** builds itself from the headings and updates with one click;
- the **navigator** (LibreOffice) or **navigation pane** (Word) lets you jump to any section;
- screen readers can move by heading, so the document is accessible.

**Why hand-formatting fails.** Making a line *look* like a heading by selecting it and making it big and bold — "direct formatting" — produces none of this: no automatic table of contents, no navigation, no PDF bookmarks, and nothing for a screen reader, which sees only large text, not a heading. This is the most common document mistake in offices, and it is also an **accessibility** failure: public-sector and corporate guidance worldwide (and the WCAG standard from Week 3) require real heading structure. Word and LibreOffice both include an **Accessibility Checker** (in Word: **Review → Check Accessibility**) that flags missing headings, missing image descriptions and low contrast — run it before you send anything important. Use styles for spacing too (the paragraph style's spacing), not rows of blank lines, which a screen reader announces as empty.

**The parts of a professional document**

- **Title page**, then an automatic **table of contents**.
- **Headings** in order: Heading 1 for chapters, Heading 2 inside them. Never skip a level.
- **Page numbers** inserted as a field in the footer, so they are always right.
- **Header or footer** with document title and version.
- **Tables** for data, with a header row; not tabs and spaces lined up by eye.
- **Lists** made with the list button, not typed dashes.
- **Images** with a short description (alt text) for people who cannot see them.
- A **version** line: "v1.2, 22 January 2027, owner: Mariama Kamara".

**PDF or editable?** Send **PDF** when people should read or print, not change (handbooks, contracts, invoices); it looks the same everywhere. Send the **editable file** (.docx or .odt) when someone must edit it. LIL uses LibreOffice (free) and the skills transfer directly to Word.

**Visual:** the linked view "Styles in action" shows a document and its navigator side by side; change Heading 1's colour or apply a heading and watch the contents and outline update.

## Watch it done

In LibreOffice Writer Mariama fixes chapter 1:

1. She clicks in the line "1. Before you drive", chooses **Heading 1** from the styles box (shortcut **Ctrl + 1**), and removes the hand-typed bold.
2. She applies **Heading 2** (**Ctrl + 2**) to the sub-sections.
3. On page 2 she uses **Insert > Table of Contents and Index > Table of Contents, Index or Bibliography**. The contents appear, with correct page numbers.
4. In the footer she uses **Insert > Field > Page Number**.
5. She right-clicks Heading 1 in the styles list, chooses **Modify**, and changes the colour to KFL teal. Every chapter heading changes at once.
6. **File > Export as PDF** gives the print copy. She saves the editable copy as `.odt` (or `.docx` for Word users).

In Word the same steps are on the **Home** (styles), **References** (table of contents) and **Insert** (page number) tabs.

## Lab

Your Lab Kit puts `W05/driver-handbook-messy.odt` (15 pages, invented content) in your folder.

1. Apply Heading 1 and Heading 2 styles to every heading. Remove all hand formatting from headings.
2. Insert an automatic table of contents after the title page.
3. Add page numbers in the footer and the title and version in the header.
4. Convert the three fake tables made with spaces into real tables with header rows.
5. Add alt text to the two images.
6. Change the Heading 1 style colour once and confirm every chapter heading changed. Update the table of contents.
7. Export as PDF. Save the editable file as .odt. Save both in `W05` and name both with the file rule.
8. Run `lil-check w05-m2` (it inspects the .odt for heading styles, a contents index, page number fields and alt text).

## Your variation

A colleague sends a contract for a customer to sign as an editable .docx. Write two sentences on the risk and what should be sent instead.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: build a professional, accessible multi-page document with styles, an automatic table of contents, page numbers and image descriptions — passing the Accessibility Checker — and export it correctly to PDF.

## Workplace note

Most companies have document templates with their styles, logo and footer built in. Always start from the template, never from an old document with someone else's tracked changes and comments still inside. Before sending a document outside, check for hidden data: comments, tracked changes and author names (File > Properties; in Word, Inspect Document).
