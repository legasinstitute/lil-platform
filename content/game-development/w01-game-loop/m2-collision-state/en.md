---
id: m2-collision-state
lang: en
title: "Collision, scoring and game state"
minutes: 120
outcomes:
  - "Detect collisions."
  - "Track score and game states."
  - "Make rules that create a game."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Turn motion into a game

Movement isn't a game until there are rules, stakes and states. Add collision detection, a score, and game states (playing, game over, restart) to turn your canvas into something you can win and lose.

## Concept

A game is rules plus feedback. **Collision detection** (rectangle overlap is enough to start) is how the world responds — the ball bounces, the player gets hit. **Scoring** gives a goal. **Game states** (title, playing, paused, game over) structure the experience — the same loop behaves differently depending on state. These three turn 'a shape moving' into 'a game you can play, win and lose'. You'll reuse these concepts in every engine; building them by hand first means you understand what the engine gives you.

## Watch it done

Ibrahim adds walls and a ball that bounces (collision), a score that ticks up, and a game-over state when the ball is missed, with a restart. The same loop now shows a title, then play, then game over, driven by a state variable. 'Rules, feedback and states,' he says. 'Now it's a game.'

## Lab

1. Add rectangle collision detection to your canvas project.
2. Add a score and win/lose conditions.
3. Add game states (title, playing, game over) with restart, driven by one state variable.
4. Commit the playable result.

## Your variation

Add a simple difficulty ramp (speed increases over time) — your first taste of game balance and pacing.

## Workplace note

Collision, scoring and state are the atoms of game logic. Building them from scratch means that when an engine offers 'areas', 'signals' and 'scenes', you know exactly what problems they solve.
