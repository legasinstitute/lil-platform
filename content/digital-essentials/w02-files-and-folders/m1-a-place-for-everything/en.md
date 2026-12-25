---
id: m1-a-place-for-everything
lang: en
title: "A place for everything"
minutes: 150
outcomes:
  - "Explain files, folders and paths."
  - "Name files with a clear, sortable convention."
  - "Create, move, rename and delete files safely."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** The shared Downloads mess

The front-desk laptop has 214 files in Downloads: invoices, photos of delivery notes, three copies of the same price list, and a file called "final FINAL (2).docx". Nobody can find anything. Please sort the folder this week and propose a naming rule the whole office can follow.

## Concept

A **file** is one piece of saved work: a letter, a photo, a spreadsheet. A **folder** holds files and other folders, like a drawer holds envelopes.

Every file has an address called a **path**. It lists the folders you open to reach it, from the top down:

- Windows: `C:\Users\aminata\Documents\KFL\Invoices\2027-01-14_invoice_sierra-cement.pdf`
- Ubuntu: `/home/aminata/Documents/KFL/Invoices/2027-01-14_invoice_sierra-cement.pdf`

Windows separates folders with `\`, Linux and the web with `/`.

The letters after the last dot are the **extension**. They tell the computer which program opens the file: `.pdf` a document to read, `.docx` a Word document, `.xlsx` a spreadsheet, `.jpg` a photo, `.zip` a compressed bundle. Windows hides extensions by default; turn them on (see the Lab), because attackers disguise programs as documents, such as `invoice.pdf.exe`.

**A naming rule** makes files sort themselves. KFL's rule, used across LIL courses:

`YYYY-MM-DD_what_who.ext`, for example `2027-01-14_invoice_sierra-cement.pdf`.

- The date comes first, written year-month-day, so files sort by date automatically.
- Lowercase words joined by hyphens, parts separated by underscores.
- No spaces and none of these characters: `\ / : * ? " < > |`. Windows refuses some of them and they break links and scripts.
- No "final", "new" or "(2)". If you need versions, use `v1`, `v2`.

**This is a professional standard, not a personal preference.** Records-management bodies (national archives, NIST) converge on the same rules: names should be unique, consistently structured, **human- and machine-readable**, and **independent of where the file is stored**, because records get moved and must still make sense. Dates follow **ISO 8601** (`YYYY-MM-DD`) precisely so they sort in chronological order. Keep names reasonably short — about 25–35 characters of description is plenty — for a concrete reason: **Windows enforces a maximum path length of 260 characters** (the whole address, folders included), so a long name buried in deep folders can become un-openable, with File Explorer and Office refusing to save or open it. And in many organisations files are **records** under a legal retention schedule — named badly, they cannot be found when an auditor or a court asks for them.

**Delete is not gone.** Deleted files go to the **Recycle Bin** (Windows) or **Trash** (Ubuntu) until it is emptied. That saves you from mistakes, and it also means "deleted" confidential files can still be read by the next user.

**Visual:** the interactive "Folder tree" shows the same folder as a tree and as a path; click any folder and its path builds up step by step.

## Watch it done

Mariama sorts ten files on Windows 11:

1. **Windows + E** opens File Explorer. In **View > Show** she ticks **File name extensions**.
2. In `Documents` she presses **Ctrl + Shift + N** to make a folder, names it `KFL`, and inside it makes `Invoices`, `Delivery-notes` and `Price-lists`.
3. She selects a file and presses **F2** to rename it: `scan0042.pdf` becomes `2027-01-09_delivery-note_kissy-depot.pdf`.
4. She drags it into `Delivery-notes`. To move between drives she uses **Ctrl + X** then **Ctrl + V**, so the file is moved, not copied.
5. Two identical price lists: she keeps the newest and deletes the other, then checks the Recycle Bin before emptying it.

On Ubuntu the same steps work in **Files**: **Shift + Ctrl + N** for a new folder, **F2** to rename, **Ctrl + H** shows hidden files.

## Lab

Your Lab Kit has placed a folder called `LIL/W02/Downloads-mess` in your Documents, with 30 files copied from KFL's front-desk laptop (all invented).

1. Turn on file name extensions (Windows: **View > Show > File name extensions**; Ubuntu Files shows them already).
2. Create `Documents/LIL/W02/KFL` with the folders `Invoices`, `Delivery-notes`, `Price-lists`, `Photos` and `To-check`.
3. Rename every file using the rule `YYYY-MM-DD_what_who.ext`. The date is in each file's name or content; if you cannot find one, put the file in `To-check`.
4. Move each file into the right folder. Delete exact duplicates only.
5. One file has a double extension. Do not open it. Move it to `To-check` and write its name in your notes.
6. Write the office naming rule in at most 6 lines and save it as `2027-01-14_naming-rule_kfl.txt` (use today's date) in the `KFL` folder.
7. Run `lil-check w02-m1`.

## Your variation

Fatmata in accounts names files like `Jan invoice Sierra Cement FINAL.pdf`. Rewrite these three names using the rule: `Jan invoice Sierra Cement FINAL.pdf` (dated 31 January 2027), `photo of truck 4.JPG` (12 February 2027), `prices new new.xlsx` (1 March 2027).

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: clean the Downloads folder to the KFL naming rule and folder structure, then write the one-page office naming rule the whole team could follow — the deliverable Mariama asked for.

## Workplace note

Shared drives at most companies already have a folder structure and a naming rule written down by IT or the records team. Find it on your first day and follow it; creating your own system next to theirs is how shared drives become unusable. Never open a file with a double extension: report it.
