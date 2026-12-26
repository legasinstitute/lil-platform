---
id: m1-movement-feel
lang: en
title: "Movement and game feel: make it feel great"
minutes: 150
outcomes:
  - "Implement responsive 2D movement."
  - "Tune jump and acceleration for feel."
  - "Add feel-enhancing details."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Make the controls feel alive

The difference between a cheap-feeling game and a great one is usually movement. Build responsive 2D character movement in Godot and tune it until it *feels* great — acceleration, a satisfying jump, and the little details players feel but never notice.

## Concept

**Game feel** is mostly movement feel, and it's tunable. A good jump isn't one value — it's acceleration and deceleration (not instant on/off), gravity, a controllable jump height, and tricks that feel 'fair': **coyote time** (you can still jump a few frames after leaving a ledge) and **jump buffering** (a jump pressed just before landing still fires). These make controls feel responsive and forgiving. You tune by feel, playing constantly. Players won't name these details, but they feel the difference between a game that's tight and one that's mushy.

## Watch it done

Ibrahim builds character movement, then tunes: adds acceleration so it's not robotic, shapes the jump arc, and adds coyote time and jump buffering. The character goes from stiff to delightful to control. 'Nobody will notice coyote time,' he says, 'but everyone will feel the game is fair and tight.'

## Lab

1. Implement 2D character movement (run and jump) in Godot.
2. Tune acceleration, gravity and jump for a good feel by playing it.
3. Add coyote time and jump buffering.
4. Commit it with a note on what you tuned and why it feels better.

## Your variation

Make a 'bad feel' version (instant movement, no coyote time) alongside, so the difference is obvious to anyone who plays both.

## Workplace note

Movement feel is the most underrated skill in game development and the first thing players judge. A developer who can make controls feel great has a huge advantage — it's what makes a game satisfying to touch.
