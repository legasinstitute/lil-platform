---
id: m2-memory-analysis
lang: en
title: "Analysing a memory image with Volatility"
minutes: 180
outcomes:
  - "Analyse a memory image."
  - "Find processes, connections and artifacts in RAM."
  - "Detect suspicious activity in memory."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Investigate what was running

Analyse a memory image to see what a system was actually doing: use Volatility (the standard memory-forensics framework) on a practice memory image to list running processes, network connections and other artifacts — and spot the suspicious activity that reveals a compromise.

## Concept

**Volatility** is the standard open-source framework for analysing memory images. From a captured image you can extract: the **process list** (what was running — and spot processes that shouldn't be there, or hidden ones), **network connections** (what the system was talking to), **command history**, loaded modules, and more. The forensic value is finding **what disk analysis can't**: malware running only in memory, a process masquerading as a system one, an unexpected connection to an attacker. You analyse a practice memory image — listing processes and connections, and identifying the suspicious activity that indicates compromise — reading the output critically (an unusual process name, a connection to an odd address, a process with no disk file).

## Watch it done

Fatmata runs Volatility on a practice image: the process list shows one with a slightly-off system name and a network connection to an unfamiliar address — a classic sign of compromise, invisible on disk. 'Memory shows what was actually running,' she says. 'A process pretending to be svchost, talking to an attacker — you see it here, nowhere else.'

## Lab

1. Analyse a practice memory image with Volatility.
2. Extract the process list, network connections and other artifacts.
3. Identify suspicious activity (odd processes, unexpected connections, memory-only artifacts).
4. Commit your analysis and findings.

## Your variation

Find one thing in memory that would not appear in a disk image, and explain why memory forensics was necessary to find it.

## Workplace note

Analysing memory with Volatility reveals what a system was actually doing — including compromises invisible on disk. It's a distinct, high-value forensic capability that catches fileless malware and live attacker activity nothing else can.
