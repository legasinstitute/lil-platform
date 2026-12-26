---
id: m2-forms-and-tables
lang: en
title: "Forms and tables"
minutes: 150
outcomes:
  - "Build an accessible HTML form with labelled inputs."
  - "Choose the right input type and mark required fields."
  - "Present structured data in a correct HTML table."
kit: "lil-web-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Kojo Addai
**Subject:** Track-a-parcel form and a delivery-times table

Customers need two things on the portal: a form to enter a tracking number, and a clear table of our delivery times per city. Build both in HTML. They will not *work* yet (no JavaScript until week 3) — today we get the structure right, because a form built wrong is impossible to make accessible or to wire up later.

## Concept

**Forms** collect input. Every control needs a **label** tied to it, or screen-reader users cannot use it:

```html
<label for="tracking">Tracking number</label>
<input id="tracking" name="tracking" type="text" required
       placeholder="e.g. KFL-88213" autocomplete="off">
```

Use the right **input type** — `email`, `tel`, `number`, `date`, `password` — because it changes the keyboard on phones and gives free validation. Mark must-fill fields `required`. Group related controls in `<fieldset>` with a `<legend>`. A `<button type="submit">` sends the form.

**Tables** are for tabular data (rows and columns), never for layout. A correct table has `<table>`, a `<thead>` with `<th scope="col">` header cells, a `<tbody>` with `<tr>` rows and `<td>` cells, and a `<caption>` naming the table.

## Watch it done

Kojo builds the form: a `<form>` with a labelled text input for the tracking number, a labelled `<select>` for the city, and a submit button. Then the table: `<caption>Delivery times by city</caption>`, a header row (City, Typical time, Cut-off), and four body rows. He tabs through the page with the keyboard — every field is reachable and announces its label.

## Lab

1. In your `kfl-portal/`, add a "Track your parcel" `<section>` with a form: a labelled, required tracking-number input and a labelled city `<select>` with your four cities, and a submit button.
2. Add a "Delivery times" `<section>` with a correct table: caption, column headers with `scope`, and at least four rows.
3. Tab through the whole page with your keyboard only. If a field has no visible focus or no label, fix it.
4. Commit your work.

## Your variation

Add a second form: a short "Contact us" form with a name, an `email` input, and a `<textarea>` for the message, all labelled and the email required.

## Workplace note

Forms and tables are where accessibility is won or lost. A developer who labels every input and builds real tables saves their team from the most common complaints — and from legal risk in regulated industries.
