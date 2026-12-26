---
id: m3-writing-to-users
lang: en
title: "Writing to users"
minutes: 150
outcomes:
  - "Write ticket replies that are clear, polite and specific."
  - "Say what happened, what the user should do and when they will hear next."
  - "Keep internal notes separate from user replies."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Our replies are hurting us

Three replies from last week made users angry. Rewrite them so that a non-technical colleague understands them and feels looked after.

## Concept

Users judge IT mostly by how we communicate. A good reply:

1. **Greets** the person by name.
2. **Quotes the ticket number** so they can refer to it.
3. **Says what happened or what we found**, in plain words.
4. **Says what the user should do now**, as numbered steps if more than one.
5. **Says when they will hear from us next**, with a time ("by 11:00", "within 30 minutes"), especially for outages.
6. **Closes** politely with your name.

Avoid: text-speak ("ur", "bc"), blame ("don't do it again"), unexplained jargon ("PSU", "BIOS", "DNS"), and guessing lists ("could be this or that or that"). If you do not know yet, say what you are checking and when you will update.

**Internal notes** are for the IT team: technical detail, what you tried, log entries. Most ticket tools let you mark a note as internal. Never put passwords, personal opinions about users, or other users' data in replies.

**Outage updates** (many users): short, regular, honest. "Internet is slow for the whole office. We are working with the provider. Next update at 10:30." Then give that update even if nothing changed.

**Interactive:** A reply that works. The printer in finance is broken. Rewrite the answer until Efua can work again.

## Watch it done

Ama rewrites a reply to Kofi: "Hello Kofi, thank you for ticket T10. I have given you read access to the Operations folder. Please sign out of Windows and back in, then open the folder from File Explorer. If it still does not appear, reply to this message and I will call you. Kind regards, Ama."

## Lab

1. Read `ITS/M1/replies-to-fix.md`.
2. Write `ITS/M1/replies-fixed.md` with headings `## R1`, `## R2`, `## R3`, each a rewritten reply (40 to 160 words) following the six parts. R2 must give a time for the next update. R3 should say what you will check, not list guesses.
3. Run `lil-check its-m1-m3`.

## Your variation

Write the internal note that should go with R3: what you know, what you will test first and why.

## Check

Answer the questions in this Mission's check.

## Workplace note

Customer satisfaction scores on a desk are driven by communication as much as by fixes. Clear writers get promoted to team lead.
