---
id: m1-privacy-and-confidential-data
lang: en
title: "Privacy and confidential data"
minutes: 150
outcomes:
  - "Decide what may, may not and must never be pasted into an AI tool."
  - "Remove personal details while keeping the useful facts."
  - "Explain why data typed into a tool may leave your control."
kit: "lil-ai-everyone@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Fatmata Bangura
**Subject:** What can we paste?

Someone pasted a full customer complaint, with phone number and address, into a free chatbot. Before we write an AI policy, I need a clear sorting of what is fine, what needs cleaning first, and what never goes in.

## Concept

When you type into an AI tool, the text is **sent to the provider's computers**. Depending on the service and its settings, it may be stored, reviewed by people, or used to improve the service. Your organisation may have an approved tool with a contract that protects its data; personal free accounts usually do not. In 2023 Samsung engineers pasted confidential source code into ChatGPT to get help with it; the company could not get the data back and banned the tool. This is not rare: surveys have found a measurable share of office staff pasting company data into AI tools. Once it leaves, it is gone.

**Three decisions**

| Decision | Examples |
|---|---|
| OK | public information, anonymous summaries, your own drafts with no personal data |
| Remove first | documents with names, phone numbers, emails, addresses, IDs; replace them with placeholders |
| Never | passwords, PINs, account and card numbers, health information, confidential HR matters, anything a contract or law forbids |

**Personal data** is any information about an identifiable person. Many countries have data protection laws that limit how it may be shared, and organisations must follow them.

**Redacting well**: remove or replace names, contacts, addresses and ID numbers; keep the facts needed for the task (parcel number, what went wrong, dates). Read it again before pasting.

**Age note**: some AI services require users to be 18 or older. If you are 17, use a service whose terms allow your age, or work only with the course's practice outputs.

**Interactive:** OK, remove first, never. Everything you paste leaves the building. Sort KFL's documents before you do.

## Watch it done

"A staff member's mobile money PIN": never, under any circumstance. "A customer complaint email including the customer's email address": remove first; the complaint itself is useful. Fatmata redacts the complaint: "[CUSTOMER] reported parcel KFL-88213 arrived 3 days late and wet; asks for a refund of SLE 450." The facts needed for a reply are all still there.

## Lab

1. Run `lil-check seed ai-w04`. Open `AI/W04/snippets.csv`.
2. Write `AI/W04/snippets-classified.csv` (`id,decision,reason`); decisions: `ok`, `remove_first`, `never`.
3. Redact `AI/W04/complaint.md` into `AI/W04/complaint-redacted.md`, keeping the parcel number and the problem.
4. Run `lil-check ai-w04-m1`.

## Your variation

Find the privacy or data settings of one AI tool you use. Can you stop your conversations being used for training? Write down what you found and the date you checked.

## Check

Answer the questions in this Mission's check.

## Workplace note

Data leaks through AI tools are a real and growing problem for employers. Staff who handle data carefully are trusted with more responsibility.
