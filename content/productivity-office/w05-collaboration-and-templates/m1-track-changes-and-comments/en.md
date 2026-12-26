---
id: m1-track-changes-and-comments
lang: en
title: "Track changes and comments"
minutes: 150
outcomes:
  - "Review a document with tracked changes."
  - "Accept and reject changes according to a decision."
  - "Reply to comments professionally."
kit: "lil-office@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mohamed Sesay
**Subject:** The customer edited our agreement

Sierra Rutile Supplies sent the delivery agreement back with tracked changes and a comment. I have decided what to accept (see `review-brief.md`). Please apply my decisions and answer their comment. Nothing they changed should slip through unseen.

## Concept

**Track changes** (Edit > Track Changes > Record, Ctrl+Shift+C) records every insertion and deletion with the author and time. Insertions are underlined, deletions struck through, with a bar in the margin. This lets two organisations negotiate a document safely.

**Manage changes** (Edit > Track Changes > Manage): a list of every change. Select one and click **Accept** or **Reject**. Never use "Accept All" on a document from another party without reading each change: one sentence can change your obligations.

Watch for the logic:
- Accepting an **insertion** keeps the new text; rejecting it removes the text.
- Accepting a **deletion** removes the text; rejecting it keeps the original text.

**Comments** (Insert > Comment, Ctrl+Alt+C) ask questions without changing the text. Reply in the thread (comment menu > **Reply**), be specific and polite, and do not delete the other party's comments unless agreed.

Before sending a final version, check no tracked changes remain and turn recording off, or send a clean PDF.

**Interactive:** Manage changes. Mr Bah sent the contract back with five changes. One of them would cost KFL dearly.

**Microsoft Office:** Review > Track Changes, Accept/Reject, New Comment and Reply.

## Watch it done

Mohamed opens Manage Changes: five changes by Alhaji Bah. He accepts the delivery days, accepts the deletion of the "no responsibility" sentence, rejects "cancel without notice", accepts the payment term, and rejects the deletion of the Sierra Leone law clause, so the clause stays. He replies to the comment naming the two contacts.

## Lab

1. Run `lil-check seed of-w05`, open `OFFICE/W05/agreement-from-customer.odt` and read `review-brief.md`.
2. Use Edit > Track Changes > Manage to accept or reject each of the five changes as the brief says.
3. Reply to the comment with the two contacts.
4. Save as `OFFICE/W05/agreement-reviewed.odt` and run `lil-check of-w05-m1`.

## Your variation

Turn on recording and make one change of your own. Look at it in Manage Changes. Then reject it.

## Check

Answer the questions in this Mission's check.

## Workplace note

Contracts, policies and reports are negotiated with tracked changes every day. A missed change can cost money; careful reviewers are trusted with important documents.
