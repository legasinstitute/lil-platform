---
id: m2-gdscript
lang: en
title: "GDScript: logic, signals and reusable scenes"
minutes: 150
outcomes:
  - "Write GDScript for game logic."
  - "Use signals to decouple objects."
  - "Instance scenes at runtime."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Script real game behaviour

Build the logic skills Godot games are made of: write GDScript for movement and rules, use signals to let objects communicate cleanly, and spawn scenes at runtime (bullets, enemies, pickups).

## Concept

**GDScript** is Godot's Python-like language. Core patterns: **scripts on nodes** drive behaviour; **signals** let a node announce something happened ('player died', 'coin collected') and other nodes respond, *without* being tightly coupled — the clean alternative to everything knowing about everything; and **instancing scenes at runtime** (spawn a bullet scene when the player shoots) is how dynamic content appears. These three — scripts, signals, instancing — are the working vocabulary of a Godot developer. Signals in particular are the engine's answer to the state/event problems you met hand-coding.

## Watch it done

Ibrahim scripts a player that emits a 'hit' signal when struck; a separate UI node listens and updates the health bar — neither knows the other's internals. He spawns bullet scenes on fire and coin scenes on a timer. 'Signals keep objects independent,' he says. 'That's how games stay maintainable as they grow.'

## Lab

1. Write GDScript for a player's movement and a game rule.
2. Use a signal so one node reacts to another's event (e.g. UI updates when the player is hit).
3. Instance a scene at runtime (spawn bullets/enemies/pickups).
4. Commit the project demonstrating all three.

## Your variation

Refactor one direct call into a signal and explain why the decoupled version is easier to extend.

## Workplace note

Scripts, signals and instancing are the daily tools of Godot development. Signals especially teach decoupling — a design skill that keeps games (and all software) maintainable as they grow.
