---
id: m1-hands-on-the-keyboard
lang: en
title: "Hands on the keyboard"
minutes: 120
outcomes:
  - "Use 20 core keyboard shortcuts on Windows and Ubuntu without looking them up."
  - "Switch between windows, tabs and desktops quickly."
  - "Take, annotate and share a screenshot that shows exactly the problem."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---


## Ticket

**From:** Mariama Kamara
**Subject:** Time is money at the front desk

I timed our front desk: booking one delivery takes 7 minutes, mostly clicking through menus. I know someone who does it in 3. Learn the shortcuts, teach them to the desk, and from now on when you report a computer problem to IT, send a screenshot that shows it, not a phone photo of the screen.

## Concept

Every trip from keyboard to mouse costs about a second or two. A hundred trips a day is several minutes; a year is days. Shortcuts are the cheapest productivity tool there is.

**The core 20** (Ubuntu uses the same keys unless shown; Super is the Windows key)

| Action | Shortcut |
|---|---|
| Copy, cut, paste | Ctrl + C, Ctrl + X, Ctrl + V |
| Undo, redo | Ctrl + Z, Ctrl + Y (Ctrl + Shift + Z in many Linux apps) |
| Save | Ctrl + S |
| Find on page or in document | Ctrl + F |
| Select all | Ctrl + A |
| Print | Ctrl + P |
| Switch windows | Alt + Tab |
| Show desktop | Windows + D (Ubuntu: Super + D) |
| Lock screen | Windows + L (Ubuntu: Super + L) |
| File manager | Windows + E (Ubuntu: Super, type "Files") |
| Clipboard history | Windows + V |
| Screenshot of an area | Windows + Shift + S (Ubuntu: Print Screen) |
| New browser tab, close tab | Ctrl + T, Ctrl + W |
| Reopen closed tab | Ctrl + Shift + T |
| Go to address bar | Ctrl + L |
| Next field in a form | Tab (Shift + Tab goes back) |
| Move by word, select by word | Ctrl + arrow, Ctrl + Shift + arrow |
| Start of line, end of line | Home, End |
| Zoom in, out | Ctrl + +, Ctrl + - |
| Snap window left or right | Windows + left/right arrow (Ubuntu: Super + left/right arrow) |

**Learn three a day.** Put a sticky note on the screen, use only the shortcut for those actions, and add three more the next day. The same principle applies to typing itself: learning to **touch-type** (type without looking, fingers on the home row) is the single biggest speed gain at a desk — free tutors like TypingClub or Keybr build it in a few weeks, and it pays back every day for the rest of your career.

**A useful screenshot** shows the whole window including the error message and the time, marks the problem with an arrow or box, and hides anything private (passwords, customer data). Paste it into the IT ticket or email with one line: what you were doing, what you expected, what happened.

**Visual:** the interactive "Shortcut trainer" shows a task ("close this tab and reopen it"); press the right keys to score, with Windows and Ubuntu modes and a 60-second challenge.

## Watch it done

Mariama books a delivery using only the keyboard: **Ctrl + L** to the booking site address bar, **Tab** through the form fields, **Ctrl + V** to paste the customer reference, **Enter** to submit, **Ctrl + P** to print the confirmation. 2 minutes 40 seconds.

When the booking site shows an error, she presses **Windows + Shift + S**, drags a box round the whole browser window, pastes it into Paint, draws a red box around the error and covers the customer phone number, then pastes it into the IT ticket.

## Lab

1. Run the Shortcut trainer in Windows or Ubuntu mode until you score 18 out of 20.
2. Time yourself on the practice booking form in `W05/booking-practice.html` twice: once with the mouse, once with the keyboard only. Record both times in `W05/keyboard-times.md` as `mouse: N seconds` and `keyboard: N seconds`.
3. Make a screenshot of the practice form's error message (click **Submit** with an empty field), mark the error, blur or cover the sample phone number, and save it in `W05` named by the file rule (for example `2028-01-10_booking-error_kfl.png`).
4. Write a three-line IT report in `W05/it-report.md`: doing, expected, happened (copy the exact error text).
5. Make a one-page shortcut card for the front desk in `W05/shortcut-card.md` with the ten shortcuts that would save them most time.
6. Run `lil-check w05-m1`.

## Your variation

Ibrahim sends IT a blurry phone photo of his screen with the message "computer not working". Rewrite his report so IT can act on it without calling him.

## Check

Answer the questions in this Mission's check.

## Task

Complete the graded task: work a short real job using shortcuts only (no mouse where a shortcut exists), and produce the kind of clear, annotated screenshot an IT ticket needs.

## Workplace note

IT help desks resolve tickets with clear screenshots and exact error messages much faster, and many prioritise them. Be careful with clipboard history and screenshots: they can capture passwords and customer data. Clear the clipboard history after handling sensitive information, and never paste screenshots of customer data into public chats.
