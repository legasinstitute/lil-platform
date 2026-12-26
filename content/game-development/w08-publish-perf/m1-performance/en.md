---
id: m1-performance
lang: en
title: "Performance: make games run smoothly"
minutes: 150
outcomes:
  - "Find performance problems."
  - "Optimise the real bottleneck."
  - "Keep a stable frame rate."
kit: "lil-game-development@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Ibrahim Conteh
**Subject:** Make it run well everywhere

A game that stutters isn't fun. Learn to find and fix performance problems: measure where time actually goes, optimise the real bottleneck (not a guess), and keep a stable frame rate, including on modest hardware and in the browser.

## Concept

Performance work is measure-first, like any optimisation. You **profile** to find where frame time actually goes (Godot's profiler, or frame-rate counters) — it's rarely where you'd guess. Common 2D culprits: too many nodes/entities (pool or cull them), expensive per-frame work (do it less often), unoptimised drawing, and heavy physics. You fix the **biggest** bottleneck, measure again, and aim for a **stable** frame rate (consistent is better than high-but-stuttery). For web builds especially, keeping it light matters. Optimising by guessing wastes time and often makes things worse; measuring is the skill.

## Watch it done

Ibrahim's game stutters with many enemies. He profiles instead of guessing — it's not the rendering he assumed, it's a per-frame loop over all entities. He fixes that one thing and the frame rate steadies. 'Measure, fix the real bottleneck, measure again,' he says. 'Guessing at performance is how you waste a day.'

## Lab

1. Create or find a performance problem in one of your games (e.g. many entities).
2. Profile to find where time actually goes (don't guess).
3. Fix the real bottleneck and confirm the improvement by measuring.
4. Commit the fix with before/after frame data and a note.

## Your variation

Test the game in a browser build and on the most modest machine you can — web and low-end performance is where games often fall over.

## Workplace note

Measuring and fixing the real performance bottleneck — rather than guessing — is a core engineering skill. A game that runs smoothly on modest and web hardware reaches far more players.
