---
id: m2-platformer-mechanics
lang: en
title: "Platformer mechanics: physics, platforms and hazards"
minutes: 150
outcomes:
  - "Use the engine's 2D physics."
  - "Build platforms, hazards and goals."
  - "Create a playable level."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Build the guts of a platformer

Build the core of a platformer: proper 2D physics interactions, solid and moving platforms, hazards that reset the player, collectibles, and a goal — a short, actually-playable level.

## Concept

A platformer is movement (last mission) plus a world that responds. Using Godot's **2D physics** (bodies, areas, collision layers) you build: solid **platforms** the player stands on, **one-way and moving platforms**, **hazards** (spikes, pits) that reset or damage, **collectibles** (using signals from W3), and a **goal** that ends the level. Collision *layers and masks* decide what collides with what (player vs world vs hazards vs pickups) — getting these right is most of platformer bug-fixing. The result is a short, genuinely playable level: the core of a real game.

## Watch it done

Ibrahim assembles a level: solid ground, a moving platform, spikes that reset the player to a checkpoint, coins that emit a collect signal, and a flag that wins the level. He sets collision layers so the player interacts with the right things. 'Movement plus a world that responds,' he says. 'Now it's a platformer.'

## Lab

1. Build platformer mechanics in Godot: solid and moving platforms, hazards, collectibles, a goal.
2. Set collision layers/masks so the right things interact.
3. Assemble a short, playable level.
4. Commit the playable level.

## Your variation

Add a checkpoint/respawn so a hazard sends the player back to the last checkpoint, not the start — a kindness players appreciate.

## Workplace note

Being able to build responsive platformer mechanics with proper physics and collision layers is core 2D game development. These same patterns (bodies, areas, layers, signals) power countless genres beyond platformers.
