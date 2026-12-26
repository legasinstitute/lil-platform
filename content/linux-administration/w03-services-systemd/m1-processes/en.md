---
id: m1-processes
lang: en
title: "Processes, signals and resource use"
minutes: 120
outcomes:
  - "Inspect and manage processes."
  - "Use signals correctly."
  - "Diagnose resource problems."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Understand what's running

A server is its running processes. Learn to inspect them (what's running, using what resources), control them with signals, and diagnose the classic problems — a runaway process, a memory hog, a zombie.

## Concept

A **process** is a running program with a PID, an owner, and resource use (CPU, memory). You inspect them (`ps`, `top`/`htop`), understand **states** (running, sleeping, zombie) and the parent/child tree, and control them with **signals** (`kill` sends signals: TERM to ask nicely, KILL to force, HUP to reload). Diagnosing resource problems — which process is eating CPU or memory, why the system is slow — is daily admin work. Understanding processes and signals is also the foundation for services (next mission), which are just managed, long-running processes.

## Watch it done

Sorie finds the system slow, runs top, spots a runaway process pinning the CPU, and sends it TERM (then KILL when it ignores TERM). He explains a zombie (a dead child not yet reaped) and why it's usually harmless. 'The system is its processes,' he says. 'See them clearly and you can fix almost anything.'

## Lab

1. Inspect running processes, their owners, states and resource use.
2. Use signals to control a process (TERM vs KILL vs HUP) appropriately.
3. Diagnose a resource problem (a CPU or memory hog) and resolve it.
4. Commit a note on processes, signals and your diagnosis.

## Your variation

Explain the difference between TERM and KILL and why you should almost always try TERM first.

## Workplace note

Understanding and managing processes is core to keeping a server healthy. It's the skill behind diagnosing slowness, resolving hung services, and understanding what services (next) really are.
