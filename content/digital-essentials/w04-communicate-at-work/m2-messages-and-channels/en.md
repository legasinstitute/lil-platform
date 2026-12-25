---
id: m2-messages-and-channels
lang: en
title: "Messages, chat and the right channel"
minutes: 120
outcomes:
  - "Choose the right channel for each message: chat, email, call or meeting."
  - "Write short work messages that can be acted on without follow-up questions."
  - "Keep work and personal chats separate and protect company information."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Our WhatsApp group is out of control

The drivers' group has 300 messages a day: jokes, voice notes, customer phone numbers, and a photo of a customer's ID card posted yesterday. Real instructions get lost. We are moving work talk to the company chat (Zulip). Please write the five rules for the new channels, and show the drivers what a good message looks like.

## Concept

**Pick the channel for the message.**

| Use | When |
|---|---|
| Chat (Zulip, Teams, Slack) | Quick questions, coordination, updates the team needs today |
| Email | Outside people, formal requests, anything that must be on record |
| Phone or video call | Urgent, sensitive, or likely to need back-and-forth |
| Meeting | Decisions that need several people, with an agenda |
| Ticket or form | Requests a team tracks (IT help, leave, purchases) |

**Synchronous vs asynchronous — the idea behind the table.** A message is *synchronous* when it needs people together at the same moment (a call, a meeting) and *asynchronous* when each person can deal with it on their own schedule (chat, email, a ticket). The modern, distributed way of working — companies like GitLab run entirely this way across 60+ countries — is to **default to asynchronous**: write it down clearly enough that someone in another place or shift can act without you in the room. It respects focus and removes the time-zone problem. Keep synchronous time for what genuinely needs it — a decision with real back-and-forth, or anything sensitive. A useful rule from remote teams: **when a thread has gone back and forth about three times without resolving, stop typing and jump on a short call.**

**Threads and topics.** Good chat tools group messages by topic. In Zulip every message has a **stream** (the channel, such as `#bo-route`) and a **topic** (the subject, such as `truck 4 tyre`). Reply in the same topic so the conversation stays together.

**A message someone can act on** has the context, the ask and the deadline in one message, not five:

- Weak: "Hi" … "Are you there?" … "About the truck" …
- Strong: "@Abu truck 4 needs a new front tyre before Thursday's Bo run. Can you book it at Kissy depot tomorrow morning? Reply here when booked."

**Mentions** (`@name`) notify one person. Use `@all` only for real emergencies.

**Voice notes** are quick to send and slow to receive: they cannot be searched or skimmed. Use text for instructions, numbers and addresses.

**Protect information.** Never post ID cards, bank details, passwords or customers' personal data in group chats. Personal messaging apps on personal phones are outside the company's control: when someone leaves, the data leaves with them.

**Status and hours.** Set your status (in a meeting, on leave) and respect other people's working hours: a message at 11 pm can wait until morning unless it is an emergency.

**Visual:** the interactive "Which channel?" deals ten situations as cards; drag each to chat, email, call, meeting or ticket, and see why.

## Watch it done

Mariama sets up the new driver stream in Zulip:

1. She creates the stream `#drivers` with the description "Work instructions and route updates. No personal data, no jokes."
2. She pins the five rules as the first topic `channel rules`.
3. She posts in topic `bo-route 2027-01-23`: "@Abu @Fatmata Bo run leaves 6:00 from Kissy depot. Load list attached. Confirm with 👍 when loaded."
4. When Abu replies in a new topic by mistake, she moves his message to the right topic.

## Lab

The LIL practice Zulip (details in your Lab Kit) has a stream `#kfl-practice` with 40 old messages copied from the drivers' group (invented).

1. Classify the 40 messages: keep in chat, move to email, should have been a call, should not have been posted. Record your answers in `W04/channel-audit.csv` (created by `lil-check seed w04`): id, channel (chat, email, call, should-not-post), personal_data (yes or no), reason.
2. Mark every message that contains personal data or a secret (there are six). In the reason column, write what should happen to it (remove, report to the data protection lead) and why.
3. Write the five channel rules, each one line, in plain words a driver will follow.
4. Rewrite three weak messages as strong ones (context, ask, deadline, mention).
5. Post one strong message in your own topic in `#kfl-practice` and reply to a classmate's in the same topic.
6. Run `lil-check w04-m2`.

## Your variation

The CEO posts a long voice note in `#drivers` about a new safety rule. Two drivers say they cannot listen while driving. Write the short message you would suggest the CEO post instead.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: audit the 40-message channel (right channel for each, flag the personal data), write the five channel rules, and rewrite three weak messages into strong, actionable ones.

## Workplace note

Many companies forbid using personal messaging apps for customer data, and data protection laws can treat a photo of an ID card in a group chat as a breach. Company chat is usually archived and can be searched by IT and legal teams: write as if it will be read later.
