---
id: m2-mail-merge
lang: en
title: "Mail merge"
minutes: 150
outcomes:
  - "Connect a letter to a data source."
  - "Insert merge fields and filter the records."
  - "Produce and check personalised letters."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** Payment reminders

Every customer who owes us money needs a polite reminder letter with their name and the amount. Last month someone typed them one by one and sent a reminder to a customer who had already paid. Use mail merge, and only write to people who owe something.

## Concept

**Mail merge** combines one **letter** with a **data source** (a spreadsheet) to produce one personalised letter per row.

Steps in LibreOffice Writer:
1. Save the data as a spreadsheet with a header row (your Clean sheet from Mission 1).
2. **Tools > Mail Merge Wizard**: Use the current document; Letter; Select Address List > Add > choose `customers.ods`, sheet Clean.
3. Insert **fields** where the data goes: Insert > Field > More Fields > Database > choose name, overdue_le. Fields appear in grey.
4. **Filter** the records: in the wizard's address list, **Filter** overdue_le > 0 (or use Edit > Exchange Database and a filtered range). This is how you avoid writing to customers who owe nothing.
5. **Preview** several records, then **Save merged document > as a single document**.
6. **Check** the result: count the letters, read two or three, check amounts are formatted (Le 12,500).

Mail merge also makes labels, envelopes and certificates. The data must be clean first: that is why Mission 1 came first.

**Interactive:** Mail merge. One letter and one table become eight letters, each with its own name and amount.

**Microsoft Office:** Mailings > Start Mail Merge > Letters; Select Recipients; Edit Recipient List > Filter; Finish & Merge.

## Watch it done

Mohamed writes a reminder: "Dear <name>, our records show Le <overdue_le> is overdue..." He connects `customers.ods`, filters overdue_le greater than 0, previews: eight letters. He saves them as one document and spot-checks three amounts against the spreadsheet.

## Lab

1. Write a short, polite reminder letter in Writer with merge fields for name and overdue amount. Save it as `OFFICE/W06/reminder-template.odt`.
2. Run the merge for customers with `overdue_le` greater than 0 only.
3. Save the merged letters as a single document `OFFICE/W06/reminders.odt`.
4. Run `lil-check of-w06-m2`.

## Your variation

Use the same data source to make address labels (File > New > Labels).

## Check

Answer the questions in this Mission's check.

## Workplace note

Mail merge turns a day of typing into ten minutes, without typing errors. It is used for reminders, certificates, invitations and payslips in organisations of every size.
