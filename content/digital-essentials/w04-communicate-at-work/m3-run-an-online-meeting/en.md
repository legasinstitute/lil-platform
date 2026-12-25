---
id: m3-run-an-online-meeting
lang: en
title: "Run an online meeting"
minutes: 150
outcomes:
  - "Prepare and send a meeting invitation with an agenda."
  - "Join, present and chair a video meeting on Jitsi with good audio and etiquette."
  - "Write minutes with decisions and actions, and send them the same day."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Weekly depot call

From next Monday we will hold a 30-minute video call with the Kissy, Bo and Kenema depots every week. You will run it. Set it up, run a practice call with two classmates this week, and send me the minutes. Data is expensive for the depots, so keep it light.

## Concept

**A meeting is expensive**: 30 minutes with six people is three hours of work. Every meeting needs a purpose, an agenda and an owner — and if the purpose is just to share information one way, it should have been a written update, not a meeting.

**The output of a meeting is decisions and action items — not the meeting itself.** Research on workplace meetings found that most knowledge workers frequently sit in meetings that end only by scheduling *another* meeting, and that over half leave without a clear idea of the next steps or who owns what. The fix is simple and strict: **every action item has a named owner and a due date.** "We'll look into that" is not an action item; "Abu books the Bo tyre by Thursday" is. Capture them as they are decided, state each decision aloud so the note-taker records it, and send the minutes the same day.

**Before**

- **Invitation:** title, date and time with time zone, length, link, agenda, and what to prepare. Send it from your calendar so it appears in everyone's calendar.
- **Agenda:** 3–5 items, each with an owner and minutes: "1. Last week's deliveries (Bo, 5 min)".
- **Test** your camera, microphone and connection five minutes early.

**During**

- Start on time. Say the purpose and the agenda.
- **Mute** when you are not speaking. Use headphones to stop echo.
- On weak connections, turn **video off**: audio matters most. Jitsi lets you lower video quality to save data.
- **Share your screen** only after closing private windows and notifications.
- The chair keeps time, gives everyone a turn, and states each decision aloud: "So we agree: Bo runs move to Tuesday."
- Ask before **recording**, and tell people where the recording will be stored.

**After**

- **Minutes** within the same day: date, attendees, decisions, actions (who, what, by when). Not a transcript.
- Actions go to the people responsible, and are checked at the next meeting.

**Accessibility:** speak one at a time, describe what you share ("the table on screen shows…"), and send materials in advance for people with slow connections.

**Visual:** the step-through "Anatomy of a 30-minute meeting" shows a timeline from invitation to minutes, with what the chair does at each point.

## Watch it done

Mariama sets up the depot call on LIL's Jitsi server:

1. She creates a meeting room named `kfl-depot-weekly`, and turns on the lobby so she admits people.
2. In her calendar she creates a recurring event: Monday 09:00–09:30 GMT, link, agenda: 1. Deliveries last week (each depot, 3 min); 2. Problems and fixes (10 min); 3. Next week's schedule (Mariama, 5 min); 4. Actions review (5 min).
3. At 08:55 she joins, tests audio, and sets video quality to low.
4. During the call she shares the delivery schedule, states each decision aloud, and types actions in the shared notes.
5. At 10:00 she emails the minutes: three decisions, four actions with names and dates.

## Lab

1. Create a calendar invitation for a 20-minute practice call with two classmates (find them in the LIL community space). Include agenda, link and preparation. Save a copy of its text as `W04/invitation.txt` (or export it as `invitation.ics`).
2. Run the call on LIL's Jitsi practice server. Rotate roles: chair, presenter, note-taker. As presenter, share your screen to show your Week 2 KFL folder.
3. During the call, practise: mute and unmute, switch video off and on, lower video quality, raise hand.
4. Write the minutes in `W04/minutes.md`, starting from `W04/minutes-template.md` (created by `lil-check seed w04`): attendees, decisions, actions (who, what, by when). Send them the same day.
5. Write three lines of feedback for the chair: one thing that worked, one to improve, one suggestion.
6. Run `lil-check w04-m3` (it checks your invitation and minutes files exist and follow the template).

## Your variation

The Kenema depot keeps dropping off the call because of poor connection. Write three practical changes that let them take part fully.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: set up and run a real 20-minute depot-style call with an agenda, then deliver minutes with decisions and action items (owner + due date) sent the same day.

## Workplace note

In companies across time zones, always write the time zone in invitations. Many organisations forbid recording without consent, and some forbid it entirely for HR or legal topics. Minutes are often the only record of a decision: if a decision is not in the minutes, people will later disagree that it was made.
