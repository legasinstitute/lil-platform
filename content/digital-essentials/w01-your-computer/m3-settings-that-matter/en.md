---
id: m3-settings-that-matter
lang: en
title: "Settings that matter"
minutes: 150
outcomes:
  - "Change display scale, language and keyboard layout — and explain why scale, not resolution, is the right way to make text bigger."
  - "Turn on accessibility features (zoom, high contrast, screen reader, captions, larger text and pointer) and treat accessibility as a workplace standard, not a favour."
  - "Choose power settings that save battery without losing work, and record every change so a set-up can be repeated."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mariama Kamara
**Subject:** Two laptops to set up before Monday

Two new colleagues start Monday. Fatmata works in English and French and finds small text hard to read. Jean-Paul, from our Rotterdam office, types in French and needs a French keyboard layout. Set up one laptop for each (or set up your own as Fatmata's, undo it, then set it up as Jean-Paul's) and **write down every setting you changed**, so IT can repeat it exactly.

## Concept

A computer should adapt to the person, not the other way round. Four groups of settings matter most at work.

**Display.** *Scale* (also called size or zoom) enlarges everything — text, icons, windows. *Resolution* should stay at the screen's **recommended (native)** value. To make things bigger, raise the **scale**, never lower the resolution (the next section explains why). Night light reduces blue light in the evening.

**Language and keyboard are two different things.** The **display language** is the language of menus and messages. The **keyboard layout** decides which letter each key types. You can read menus in English and type on a French **AZERTY** layout at the same time. Switch layouts with **Windows + Space** (Windows) or **Super + Space** (Ubuntu).

**Accessibility.** These features help everyone, not only people with a disability:
- **Magnifier / Zoom** enlarges part of the screen (**Windows + plus**; Ubuntu: turn on **Zoom** in Accessibility).
- **High contrast** makes text and edges stand out.
- A **screen reader** reads the screen aloud: **Narrator** on Windows (**Windows + Ctrl + Enter**), **Orca** on Ubuntu (**Super + Alt + S**).
- **Live Captions** turn speech into text in meetings and videos (Windows 11).
- **Larger text** and a **bigger mouse pointer**.

**Power.** On battery, a balanced or power-saving mode lasts longer; turning the screen off after a few minutes saves the most. Sleep after 15–30 minutes is a safe default — your work stays in memory.

**Interactive:** Scale or resolution?. Fatmata cannot read the small text. There are two ways to make it bigger, and one of them blurs the whole screen.

## Scale vs resolution — what is actually happening

A flat screen has a fixed grid of physical pixels: its **native resolution**. It looks sharpest when the computer draws exactly that many pixels, because each drawn pixel lands on one real pixel.

When you **lower the resolution** below native to make things bigger, the computer now draws a smaller image than the screen has pixels for, so the GPU or the monitor has to **stretch** it to fill the panel — and because the maths rarely divides evenly, edges and text get **interpolated** (smeared across pixels). That is the blur.

**Scaling** does the opposite and keeps everything sharp: the screen stays at native resolution, and the system simply draws text and icons **larger** — and text is a vector shape, so it stays crisp at any size. (The one wrinkle: an old app that is not "DPI-aware" can still look slightly fuzzy when scaled, because the system blows up its fixed-size picture; modern apps handle it cleanly.) 150% scale, for reference, means 144 DPI.

**The rule for the job:** keep the recommended resolution, raise the **scale**. Changing the resolution to enlarge text is the classic beginner mistake — it blurs the whole screen.

## Accessibility is a standard, not a favour

Setting up a laptop so a colleague can actually read it is not a nicety — in most of the world it is an expectation written into standards and, increasingly, law.

The international baseline is **WCAG** (Web Content Accessibility Guidelines), built on four principles — content should be **Perceivable, Operable, Understandable and Robust** ("POUR"). Governments build on it: Europe's **EN 301 549** incorporates WCAG and extends it to hardware and software (and underpins the **European Accessibility Act**); the United States' **Section 508** requires WCAG for federal technology; and countries from Canada and Australia to Japan, India and Kenya have adopted the same framework. The practical point for you: knowing how to turn on larger text, high contrast, a screen reader and captions — and doing it as a normal part of setting up a machine — is a professional skill employers expect, not an optional extra.

## Watch it done

Mariama sets up Fatmata's laptop on Windows 11:
1. **Settings → System → Display → Scale**: 100% → 125%. Larger and still sharp (resolution left at recommended).
2. **Settings → Time & language → Language & region → Add a language**: French (France) with its language pack. English stays the display language; French is added for typing and spelling.
3. **Settings → Accessibility → Text size**: slider to ~120%, then **Apply**.
4. **Settings → Accessibility → Mouse pointer and touch**: pointer size 3.
5. **Settings → System → Power & battery**: screen off after 5 min on battery, sleep after 15 min.
6. She writes each change into the settings record: where, from what, to what.

## Lab

1. Open `kfl-settings-record` from this lesson's files.
2. Set your laptop up as **Fatmata's**: larger scale, larger text, English display with French added, bigger pointer, battery settings as above. Record every change — and confirm you raised *scale*, not lowered *resolution*.
3. Turn on the **screen reader** for one minute, listen to it read the Settings window, then turn it off. Record how you toggled it.
4. Undo Fatmata's settings and set the laptop up as **Jean-Paul's**: French display language (if installable on your system), French **AZERTY** layout, normal scale. Record every change.
5. Switch between two keyboard layouts with the shortcut and type `Le déjeuner est à midi` on AZERTY.
6. Return the laptop to the settings you prefer; save the completed record in `Documents/LIL`.

## Your variation

Kwame in Accra has weak eyesight and often works on a bus with a low battery. Choose the three settings that would help him most, explain each in one line, and add them to the record as a third profile — at least one must be an accessibility setting and one a power setting.

## Check

Answer this Mission's check questions.

## Task

Complete the graded task: produce the repeatable settings record for both colleagues, with the accessibility and display choices made correctly (scale, not resolution).

## Workplace note

Writing down every setting you change is how a set-up becomes **repeatable, checkable and reversible** — the first step toward the **configuration management** you will meet in Computing Core, where whole fleets are configured from a written definition rather than by hand. The classic mistake this prevents: lowering the screen resolution to enlarge text, which blurs everything. Change the scale instead — and record it.
