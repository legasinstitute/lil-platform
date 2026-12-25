---
id: m1-email-that-gets-answered
lang: en
title: "Email that gets answered"
minutes: 150
outcomes:
  - "Write a professional email with a clear subject, one purpose and a specific request."
  - "Use To, Cc, Bcc, Reply and Reply all correctly."
  - "Attach, link and sign emails safely, and spot a suspicious one."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Sierra Cement still has not paid

Sierra Cement owes us for three deliveries from January. Their accounts officer, Mr Koroma, has not replied to two emails from Ibrahim. Please read Ibrahim's last email (in your Lab folder), tell me why it did not work, and write the one we will send today. Copy me. Be polite, firm and clear.

## Concept

A busy person reads the **subject line** and the **first two lines**, then decides whether to act now, later, or never. Write for that reader.

**Lead with the bottom line (BLUF).** Professionals — the technique comes from military correspondence, where it is called **Bottom Line Up Front (BLUF)** — put the key point and the request in the *first* sentence, then the supporting detail, which is the reverse of the "build up to it" style many of us learned in school. The reader should know what you want and by when before they read anything else, and the first line should signal the response required ("Action needed by Friday" vs "For your information"). The one exception is a sensitive or emotional message, where a line of context and care should come first.

**Structure of a working email**

1. **Subject:** what it is about and what is needed. `Payment due: invoices 0091, 0094, 0101 (total Le 48,500)` beats `Hello` or `Urgent!!!`.
2. **Greeting:** `Dear Mr Koroma,` for a first or formal contact; `Hello Aminata,` inside the team.
3. **Purpose in the first sentence:** what you want and why.
4. **Facts:** short, specific, in a list if there are several (numbers, dates, amounts).
5. **One clear request with a deadline:** "Please confirm the payment date by Friday 24 January."
6. **Close and signature:** name, role, organisation, phone. Set your signature once in your email settings.

**Tone:** polite, neutral, never emotional. Write nothing you would not want forwarded to the person's manager, because it may be. Avoid capital letters for emphasis; they read as shouting.

**Who receives it**

- **To:** people who must act.
- **Cc:** people who should know but need not act.
- **Bcc:** hidden recipients. Use it when emailing many outside people who should not see each other's addresses. Do not use it to hide a copy from someone in the conversation.
- **Reply** answers the sender only. **Reply all** answers everyone: use it only if everyone needs your reply.

**Attachments and links:** name attachments by the file rule, mention them in the text ("attached: the three invoices"), and check the size (many systems limit attachments to around 20–25 MB). For large or frequently updated files, share a link with the right permission (Week 2).

**Suspicious email:** unexpected urgency, a request to pay or change bank details, a sender address that almost matches a real one, or a link whose address (shown when you hover) does not match the text. Do not click, reply or forward to colleagues; report it the way your organisation asks. Online Safety for Everyone covers this in depth.

**Visual:** the interactive "Fix this email" shows a weak email; click each part (subject, opening, facts, request, recipients, signature) to see the problem and a better version side by side.

## Watch it done

Mariama rewrites a weak request in front of you:

*Before:* Subject `hi`. "Hello, hope you are fine, please we are still waiting for the money, kindly do the needful. Thanks."

*After:*

> **Subject:** Payment due: invoices 0091, 0094, 0101 (total Le 48,500)
>
> Dear Mr Koroma,
>
> I am writing about three KFL invoices for January deliveries that are now 30 days overdue.
>
> - Invoice 0091, 11 January, Le 15,000
> - Invoice 0094, 18 January, Le 18,500
> - Invoice 0101, 28 January, Le 15,000
>
> Copies are attached. Please confirm by Friday 24 January the date on which payment will be made, or tell me if anything is preventing it.
>
> Kind regards,
> Mariama Kamara
> Office Manager, Kestrel Freight & Logistics, Freetown
> +232 00 000 000

She puts Mr Koroma in **To**, the KFL accounts lead in **Cc**, attaches the three PDFs named by the file rule, and reads it once aloud before sending.

## Lab

Run `lil-check seed w04`. It creates `Documents/LIL/W04/email-lab/` with an `inbox` (Ibrahim's original email and the replies, as .eml files any mail app or text editor opens), `attachments` (the invoices and the statement) and an empty `outbox`. Nothing is sent anywhere.

Write each email in your mail app and save it as an .eml file into `outbox` (Thunderbird: **File > Save As**; Outlook: **File > Save As**), or write it in a text file that starts with `To:`, `Cc:`, `Subject:` and `Attachments:` lines, then a blank line, then the message.

1. List five problems with Ibrahim's email, one line each.
2. Write the new email to Mr Koroma using the structure above. Put the right people in To and Cc (Mariama asked to be copied). Attach the three invoices. Save it as `outbox/1-payment.eml` (or `.txt`).
3. Set up an email signature in your mail app (name, role, organisation, phone; a placeholder number is fine).
4. Read Mr Koroma's reply in `inbox`. He asks for a statement of account. Reply to him only, with one sentence and the right attachment. Save it as `outbox/2-statement.eml` (or `.txt`).
5. One more email in `inbox` claims to be from Sierra Cement and asks you to update their bank details. Do not act on it. Write two lines in `email-lab/fraud-notes.txt` explaining what is suspicious and what you would do.
6. Run `lil-check w04-m1`.

## Your variation

Write a two-paragraph email to a new client, Freetown Builders Ltd, introducing KFL's weekly delivery service to Bo and Kenema and asking for a 20-minute call next week. Under 150 words.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: diagnose why Ibrahim's email failed, then write the BLUF, correctly-addressed replacement (plus the statement reply and the fraud note) — the email KFL actually sends today.

## Workplace note

In many companies, email is a legal record: it can be used in disputes, audits and court. Keep it factual. Invoice fraud through fake "change of bank details" emails is one of the most common and costly attacks on businesses; most finance teams now require a phone call to a known number before any bank detail is changed. Follow that rule even when the email looks perfect.
