---
id: m2-save-progress
lang: en
title: "Saving, loading and progression"
minutes: 120
outcomes:
  - "Save and load game state."
  - "Persist progression safely."
  - "Handle save data robustly."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Let players keep their progress

Players expect their progress to stick. Implement saving and loading: level reached, score, settings — stored safely so a player can close the game and come back. Handle missing or corrupt saves gracefully.

## Concept

**Saving** persists game state (progress, unlocks, settings) to disk (or browser storage for web builds) so it survives closing the game. You decide what to save (level reached, high scores, options), serialise it (JSON is simple and debuggable), write it safely, and **load** it on start — handling the real cases: **no save yet** (first run), and a **corrupt or old save** (don't crash — fall back to defaults). Robust save/load is a mark of a finished game; a game that loses progress or crashes on a bad save feels broken, however good the gameplay.

## Watch it done

Ibrahim saves progress and settings as JSON, loads them on start, and tests the edge cases: a fresh install (no save → defaults) and a deliberately corrupted file (→ defaults, no crash). 'Players will close your game mid-level,' he says. 'If their progress vanishes or it crashes on a bad save, the game feels broken.'

## Lab

1. Implement saving of progress, score and settings.
2. Load them on start; apply saved settings.
3. Handle no-save (first run) and corrupt/old-save cases without crashing (fall back to defaults).
4. Commit the save/load system with its edge cases tested.

## Your variation

Add a 'clear save' option and confirm it resets cleanly — useful for players and essential for testing.

## Workplace note

Robust save/load is a real engineering skill (serialisation, edge cases, data integrity) and a mark of a finished game. Losing a player's progress is one of the fastest ways to lose a player.
