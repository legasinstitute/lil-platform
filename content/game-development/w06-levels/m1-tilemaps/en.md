---
id: m1-tilemaps
lang: en
title: "Tilemaps: build worlds efficiently"
minutes: 120
outcomes:
  - "Use tilemaps to build levels."
  - "Set up tile collisions."
  - "Design a level with tiles."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Build worlds the efficient way

Placing every block by hand doesn't scale. Learn tilemaps: paint levels from a tileset with collision built in, and design a proper level efficiently — the way real 2D games are built.

## Concept

A **tilemap** lets you build a world from a grid of reusable **tiles** (a tileset), painting levels quickly with collision, one-way platforms and properties baked into the tiles themselves. This is how virtually all 2D games build their worlds — far faster and more flexible than hand-placing objects. In Godot you set up a TileSet (tiles + their collision/properties) and paint a TileMap. Beyond efficiency, tilemaps make **level design** practical: you can iterate on a level's layout in minutes, which is where a lot of a platformer's quality actually lives.

## Watch it done

Ibrahim builds a tileset with collision on the solid tiles and paints a level in minutes — ground, platforms, walls — then tweaks the layout live. 'Hand-placing blocks is why beginners' levels are tiny,' he says. 'Tilemaps are how you build real worlds fast enough to iterate on them.'

## Lab

1. Create a TileSet with collision and properties on the tiles.
2. Paint a level with a TileMap.
3. Iterate on the layout quickly to improve it.
4. Commit the tilemap-based level.

## Your variation

Add a second tile layer (e.g. background decoration behind the collidable layer) for depth — a simple way to make levels look richer.

## Workplace note

Tilemaps are how 2D games are actually built. Mastering them lets you create large, varied levels fast enough to iterate on their design — which is where much of a game's quality comes from.
