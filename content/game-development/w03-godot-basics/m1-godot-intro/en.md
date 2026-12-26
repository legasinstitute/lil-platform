---
id: m1-godot-intro
lang: en
title: "Godot: nodes, scenes and the editor"
minutes: 120
outcomes:
  - "Navigate the Godot editor."
  - "Explain nodes and scenes."
  - "Build and run a simple scene."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Move up to a real engine

Hand-coding taught you the fundamentals; now use a real, free, industry engine to go faster. Learn Godot's core ideas — nodes and scenes — and build and run your first simple scene.

## Concept

**Godot** is a free, open-source engine used by real studios and indies, and it exports to the web so your games stay live and shareable. Its model is simple and powerful: everything is a **node** (a sprite, a collision shape, a camera, a script), nodes form trees, and a tree you save and reuse is a **scene** (a player, an enemy, a level — each a scene you compose). You script behaviour in **GDScript** (Python-like). Understanding nodes-and-scenes is the key that unlocks the whole engine: you build games by composing small, reusable scenes. The loop, collision and state you hand-coded are all here — the engine just handles the plumbing.

## Watch it done

Ibrahim opens Godot, builds a scene with a sprite node and a script that moves it, and runs it — the same movement he hand-coded, in a fraction of the lines. He saves the player as a reusable scene. 'Nodes and scenes,' he says. 'Learn those and Godot opens up. And it exports to the web, so our games stay live.'

## Lab

1. Install Godot and learn the editor layout.
2. Build a scene with a node and a GDScript that moves it with input.
3. Save it as a reusable scene and run it.
4. Commit the project and a short note on nodes vs scenes.

## Your variation

Recreate your week-1 movement in Godot and note how much less plumbing you had to write.

## Workplace note

Godot is a genuine, employable, free engine. Learning its node/scene model — after understanding the fundamentals by hand — lets you build real games fast, and export them to the web so they stay live and shareable.
