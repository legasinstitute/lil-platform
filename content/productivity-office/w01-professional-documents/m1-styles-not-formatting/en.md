---
id: m1-styles-not-formatting
lang: en
title: "Styles, not formatting"
minutes: 120
outcomes:
  - "Explain why styles beat manual formatting."
  - "Apply Title, Heading and list styles in LibreOffice Writer."
  - "Use the Navigator to check a document's structure."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay, Operations Manager
**Subject:** The fuel memo looks like a ransom note

Someone typed the fuel memo with bold here, size 16 there, and underlines everywhere. It looks different on every page and the headings don't show in the Navigator. Please fix it properly so we can reuse it.

## Concept

**Manual formatting** means selecting text and pressing Bold, changing the size, the colour. It works for one line and fails for a whole document: every heading ends up slightly different, and changing them all means doing it again by hand.

**Styles** are named sets of formatting. You mark each piece of text by **what it is** (Title, Heading 1, Heading 2, Body Text, List) and the style decides **how it looks**. Change the style once and every heading in the document changes.

Styles also give the document **structure**. Headings appear in the Navigator (F5), make tables of contents possible, become bookmarks in PDFs, and let screen-reader users jump between sections. That is why employers and governments ask for styled documents: accessibility standards such as WCAG, and the WebAIM guidance that builds on them, treat real heading structure (not just big bold text) as the thing that makes a document usable by everyone, including people using assistive technology.

Rules that work everywhere:
- One **Title** per document.
- **Heading 1** for main sections, **Heading 2** for sub-sections. Never skip a level.
- Use **list styles** for lists, not typed dashes.
- Never press Enter twice for space; set spacing in the style.

**Visual:** the before-and-after "Styled memo" shows the same memo with manual formatting and with styles, and the Navigator for each.

**Microsoft Office:** the same styles exist in Word (Home > Styles). Files keep their styles when saved as .docx.

## Watch it done

Mohamed opens the Styles deck (F11), clicks in "Why we need to act", and double-clicks **Heading 1**. He does the same for the other three section titles. He clicks the first line and chooses **Title**. He selects the three driver actions and clicks **Format > Bullets and Numbering** (or the bulleted list button). Pressing F5 opens the Navigator: four headings, in order. He right-clicks Heading 1 > Modify and changes the font colour once; all four headings change together.

## Lab

1. Run `lil-check seed of-w01`, then open `OFFICE/W01/memo-raw.odt` in LibreOffice Writer.
2. Apply **Title** to the first line, **Heading 1** to the four section titles, and a bulleted list to the three driver actions.
3. Modify Heading 1 once (for example colour or spacing above) and watch every heading change.
4. Check the structure in the Navigator (F5).
5. Save as `OFFICE/W01/memo-styled.odt` (File > Save As, keep the ODF format).
6. Run `lil-check of-w01-m1`.

## Your variation

Open any long document you have (a school report, a policy). Open the Navigator. Does it show headings? If not, how much time would styles save the next person who edits it?

## Check

Answer the questions in this Mission's check.

## Workplace note

People who use styles are faster and produce documents that stay consistent. Recruiters who test office skills often ask candidates to "apply heading styles and insert a contents page": this is that test.
