---
id: m2-enemy-ai
lang: en
title: "Simple enemy AI and encounters"
minutes: 150
outcomes:
  - "Implement basic enemy behaviours."
  - "Use states for AI."
  - "Design fair, fun encounters."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Make the world fight back

Enemies make a game. Implement simple enemy AI — patrol, chase, attack — using a state machine, and design encounters that are fair and fun rather than cheap or trivial.

## Concept

Most game 'AI' is simple and effective: a **state machine** (idle → patrol → chase → attack → return) driven by conditions (sees player? in range?). You don't need machine learning — clear states and transitions make enemies feel purposeful. The design side matters as much: encounters should be **fair** (telegraphed attacks, reaction time, no cheap deaths) and **fun** (require skill, not luck). You'll reuse the state-machine idea from W1 and the signals from W3. Good enemies are the difference between a world that's alive and one that's a static backdrop.

## Watch it done

Ibrahim gives an enemy a state machine: it patrols, chases when it sees the player, attacks in range (with a telegraph so it's dodgeable), and returns when it loses sight. He tunes it to be a fair challenge, not a cheap killer. 'Simple states, telegraphed attacks,' he says. 'That's 90% of good enemy design.'

## Lab

1. Implement an enemy with a state machine (patrol, chase, attack, return).
2. Telegraph attacks so they're fair to react to.
3. Design an encounter that's challenging but fair.
4. Commit it with a note on the states and why the encounter is fair.

## Your variation

Add a second enemy type that plays differently, so encounters can combine them — the start of interesting enemy design.

## Workplace note

Enemy AI via state machines is a core, reusable game skill, and designing fair-but-challenging encounters is where combat games live or die. Fair enemies make players feel skilled; cheap ones make them quit.
