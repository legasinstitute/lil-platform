---
id: m1-ui-menus
lang: en
title: "UI, menus and HUD"
minutes: 120
outcomes:
  - "Build menus and a HUD."
  - "Manage scene transitions."
  - "Make UI clear and usable."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Give the game a front end

A game needs more than gameplay: a title screen, a HUD showing score/health, a pause menu, and clean transitions between them. Build the UI layer that makes your game feel like a product.

## Concept

Players meet your game through its **UI**: a **title/main menu** (play, options, quit), an in-game **HUD** (score, health, lives — unobtrusive but readable), a **pause menu**, and **game-over/win** screens, with clean **scene transitions** between them (and the game-state thinking from W1 again). Godot's Control nodes and anchors handle layout that adapts to screen size. Good game UI is clear and gets out of the way; it's also what makes a project feel finished rather than like a tech demo.

## Watch it done

Ibrahim builds a title screen, a HUD that shows score and health clearly without clutter, a pause menu, and smooth transitions between scenes. The same gameplay now feels like a real game with a front and back. 'The UI is the frame around the fun,' he says. 'A game without it feels unfinished.'

## Lab

1. Build a title/main menu, an in-game HUD, a pause menu and win/lose screens in Godot.
2. Handle clean transitions between these scenes.
3. Make the HUD readable and unobtrusive.
4. Commit the game with its full UI layer.

## Your variation

Make the UI scale correctly to different window sizes using anchors — so it looks right whether played small or full-screen.

## Workplace note

A clean UI layer is what makes a game feel like a product rather than a prototype. It's also a transferable skill — the same layout and state thinking applies to app and web UI.
