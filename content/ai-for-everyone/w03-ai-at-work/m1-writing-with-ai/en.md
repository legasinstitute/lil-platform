---
id: m1-writing-with-ai
lang: en
title: "Writing with AI"
minutes: 150
outcomes:
  - "Turn a padded AI draft into clear, specific writing."
  - "Keep a record of what you changed and why."
  - "Disclose AI use where your organisation expects it."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** Customers hate this email

The AI-written delay email is long, vague and full of empty phrases. Rewrite it so a customer knows exactly what happened and when the parcel will arrive.

## Concept

AI drafts often have the same problems: **padding** ("we regret to inform you"), **clichés** ("working tirelessly round the clock"), **vagueness** (no dates, no reasons), and a tone that sounds formal but says nothing.

**Plain-language editing**
- Lead with what the reader needs: what happened, what happens next, when.
- Use specific facts: parcel number, new date, reason in a few words.
- Short sentences, everyday words, active voice ("we will deliver" not "delivery will be effected").
- Remove anything that does not help the reader act.

**Keep an edit log** when work matters: what you changed and why. It shows your judgement and helps the next person.

**Disclosure**: many organisations ask staff to say when AI helped write something important. Follow your organisation's policy; KFL asks for a short line in internal records ("Drafted with AI; checked and edited by [name]").

**Visual:** the before-and-after "From padding to plain" shows the draft with padding struck through and the specific facts that replaced it.

## Watch it done

"We regret to inform you that due to unforeseen circumstances beyond our control your esteemed consignment has experienced a delay in transit" becomes "Your parcel KFL-88213 is delayed because the Bo road is closed." Then the most important line: "It will arrive on Friday 14 March." Fatmata logs: "Replaced padding with the reason; added the new date; removed 'do not hesitate'; added the helpline hours."

## Lab

1. Run `lil-check seed ai-w03` and open `AI/W03/email-draft.md`.
2. Rewrite it in `AI/W03/email-final.md` (120 words or fewer): reason, new delivery date, what the customer can do, contact hours. Invent realistic details.
3. Log at least five changes in `AI/W03/edit-log.csv` (`change,reason`).
4. Add a disclosure line ("Drafted with AI; checked and edited by ...") in the email's internal note or in `AI/W03/disclosure.md`.
5. Run `lil-check ai-w03-m1`.

## Your variation

Ask an AI assistant to make your final version "more professional". Did it add padding back? What would you keep?

## Check

Answer the questions in this Mission's check.

## Workplace note

Editors who can make AI text clear and specific are valued in every team. Clear customer messages reduce calls and complaints.
