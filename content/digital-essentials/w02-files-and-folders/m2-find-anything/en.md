---
id: m2-find-anything
lang: en
title: "Find anything in seconds"
minutes: 120
outcomes:
  - "Search for files by name, type and date."
  - "Recognise common file types and the programs that open them."
  - "Compress and extract ZIP files."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Customs needs three documents in 20 minutes

The customs agent at the port needs last week's Sierra Cement invoice, the photo of the damaged pallet and every delivery note from Kissy depot, sent as one attachment. Please find them and send me one ZIP file.

## Concept

**Search beats scrolling.** Both Windows and Ubuntu index your files so search is fast. You can search by:

- **part of the name**: `sierra` finds every file with "sierra" in its name;
- **type**: on Windows type `*.pdf` or `kind:picture`; on Ubuntu Files use the search filter for type;
- **date**: on Windows `datemodified:last week`; on Ubuntu Files the search filter for when the file was last changed.

Good names (Mission 1) make search work: `kissy` finds every Kissy depot file because the name says so.

**Search like a power user.** Windows File Explorer understands a real query language, **Advanced Query Syntax (AQS)** — the same syntax IT and power users rely on. You combine a property, a colon and a value, with `AND`/`OR`/`NOT` and ranges:

- `kind:picture` or `kind:document` — by type
- `datemodified:last week` or `modified:2027-01-01..2027-01-31` — a date range (`..` means "between")
- `size:>1mb` or `size:1mb..10mb` — by size
- `author:aminata`, `foldername:invoices`, `*.pdf` — by author, folder or extension
- combine them: `sierra-cement kind:document modified:last week`

(AQS relies on the search **index**; if results look incomplete, the index may still be building.) On **Linux the command line** does the same job and scales to thousands of files: `find Documents -name "*.pdf"` (by name/metadata), `locate kissy` (fast, from a prebuilt database), and `grep -r -i "sierra" .` (search *inside* files by content). These are exactly what you would use to find one record among thousands on a server.

**Common file types**

| Extension | What it is | Opens with |
|---|---|---|
| `.pdf` | Document for reading and printing | Any browser, a PDF reader |
| `.docx` / `.odt` | Editable text document | Word, LibreOffice Writer |
| `.xlsx` / `.ods` | Spreadsheet | Excel, LibreOffice Calc |
| `.jpg` / `.png` | Photo / image | Photos, any browser |
| `.txt` / `.csv` | Plain text / table as text | Any text editor |
| `.zip` | Several files packed into one | Built into Windows and Ubuntu |
| `.exe` / `.msi` | Windows program | Runs code: only from trusted sources |

**ZIP files** pack many files into one smaller file, which is easier to attach and send. **Extract** before you edit what is inside; editing inside a ZIP often loses your changes.

**Visual:** the step-through "What a ZIP does" shows three files being packed, shrunk, sent as one, and unpacked on the other side.

## Watch it done

On Windows 11 Mariama opens File Explorer, clicks **Documents**, and types in the search box at the top right:

1. `sierra-cement datemodified:last week` finds the invoice.
2. `kissy delivery-note` finds four delivery notes.
3. `pallet` finds the photo.

She selects all six files (hold **Ctrl** and click each), right-clicks, and chooses **Compress to ZIP file** (on newer Windows 11: **Compress to > ZIP File**). She names it `2027-01-22_customs-pack_kfl.zip`.

On Ubuntu she uses **Ctrl + F** in Files, selects the files, right-clicks and chooses **Compress**.

## Lab

Use the KFL folder you sorted in Mission 1.

1. Find, using search only, every invoice from Sierra Cement. Write how many there are in `W02/find-answers.md` (one line per answer for steps 1 to 3).
2. Find every photo taken in January 2027.
3. Find the most recent price list.
4. Put the Sierra Cement invoices and the most recent price list into one ZIP named with the rule.
5. Extract your ZIP into a new folder `W02/zip-test` and check that every file opens.
6. Run `lil-check w02-m2`.

## Your variation

A colleague sends you `report.zip`. When you open it, it contains `report.docm` and a message saying "enable macros to view". Write two sentences: what you do and why.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: find the three customs documents using search operators only (no scrolling), and deliver them as one correctly-named ZIP — the attachment Mariama needs for the port.

## Workplace note

Email systems and security tools often block ZIP files that contain programs or are password-protected, because attackers use them to hide malware. If a ZIP you expected is blocked, ask the sender to share the files a different way; do not ask IT to switch the filter off.
