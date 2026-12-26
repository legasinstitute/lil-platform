---
id: m1-game-loop
lang: en
title: "The game loop: input, update, render"
minutes: 120
outcomes:
  - "Explain the game loop."
  - "Render to a canvas each frame."
  - "Handle input and movement."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Understand what a game really is

Before any engine, understand the heartbeat of every game: the loop. In plain JavaScript on an HTML canvas, build a loop that reads input, updates state, and draws a frame — and move a shape around with the keyboard.

## Concept

Every game, from Pong to a AAA title, runs a **game loop**: each frame it (1) reads **input**, (2) **updates** game state (positions, physics, logic), and (3) **renders** the current state to the screen, then repeats ~60 times a second. You use `requestAnimationFrame` to drive it and **delta time** (time since last frame) so movement is the same speed on fast and slow machines. Understanding this loop from scratch — before an engine hides it — is what makes everything else make sense. A game is just state changing over time, drawn every frame.

## Watch it done

Ibrahim writes a 30-line loop: clear the canvas, read which keys are down, move a rectangle by speed × delta time, draw it, repeat. The rectangle glides smoothly under the arrow keys. He changes the frame rate and shows delta-time keeps the speed constant. 'That loop,' he says, 'is the engine of every game ever made.'

## Lab

1. Set up an HTML canvas and a requestAnimationFrame game loop.
2. Read keyboard input and move a shape using delta time.
3. Keep movement speed constant regardless of frame rate.
4. Commit the loop and a short note explaining input/update/render.

## Your variation

Add a second controllable shape and make them unable to overlap — your first taste of collision and game rules.

## Workplace note

Understanding the game loop from first principles is the foundation. Developers who learned only inside an engine often hit a wall; those who know what the engine is doing underneath debug and design with confidence.
