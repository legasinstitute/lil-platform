---
id: m1-cpu-memory-storage
lang: en
title: "CPU, memory and storage"
minutes: 120
outcomes:
  - "Explain what the CPU, memory (RAM) and storage each do when a program runs."
  - "Read a machine's CPU cores, RAM and storage from the command line on Windows and Linux."
  - "Predict which component limits a slow machine."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah, IT lead (Accra)
**Subject:** Welcome, and the Bo laptop "is slow"

Welcome to IT. First ticket: the Bo depot says their laptop is "very slow". Before anyone buys anything, I want to know which part is the bottleneck. Learn how the three main parts work together, then collect the facts from the command line, not from guesses.

## Concept

When you start a program, three parts work together:

- **Storage** (SSD or hard disk) keeps programs and files when the power is off. Large and slow compared with memory. An SSD reads data in fractions of a millisecond; an old hard disk takes several milliseconds per random read because a head has to move.
- **Memory (RAM)** holds the programs and data in use right now. Much faster than storage, but empty when power goes off. When RAM is full, the operating system moves pieces of memory out to storage (**paging** or **swap**), and everything slows dramatically.
- **CPU** (processor) executes instructions, billions per second. A **core** is one independent worker; most CPUs have several. The CPU has small, very fast **caches** close to it, because even RAM is slow by its standards.

**From disk to CPU:** the operating system loads the program's code from storage into RAM; the CPU fetches instructions from RAM (through its caches), decodes and executes them, and writes results back.

**Bottlenecks**

| Symptom | Likely limit |
|---|---|
| Everything slow, disk light always on, RAM use near 100% | Too little RAM (paging) |
| One program slow, CPU at 100% | CPU (or a runaway process) |
| Slow to start programs, old hard disk | Storage |
| Slow only for websites | Network (Week 4) |

**Units:** 1 GB = 1,000 MB in storage marketing; operating systems often show GiB (1,024 MiB). A "256 GB" SSD shows about 238 GB in Windows. Not a fault.

**Visual:** the step-through "A program from disk to CPU" follows `notepad.exe` (or `gedit`) from the SSD into RAM, through the cache, to instructions running on one core.

## Watch it done

Kwame collects facts on the Bo laptop (Windows, PowerShell):

```powershell
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, Size
```

Result: 2 cores, 4 GB RAM, an HDD. Task Manager (**Ctrl + Shift + Esc**) shows memory at 96% with only a browser and the delivery app open. Verdict: RAM first, then an SSD.

On Ubuntu the same facts come from `lscpu`, `free -h` and `lsblk -d -o NAME,ROTA,SIZE` (ROTA 1 means a spinning disk).

## Lab

1. Run `lil-check seed cc-w01`. It creates `CC/W01/` with `sysinfo.ps1` and `sysinfo.sh`, two short scripts that print CPU, RAM and disk facts.
2. Run the script for your system and save the output as `CC/W01/my-machine.txt`. Read each line and explain it in a comment underneath.
3. Open the three "slow machine" cases in `CC/W01/slow-cases.md` and name the bottleneck for each, with the evidence.
4. Write Kwame a five-line reply for the Bo laptop: the facts, the bottleneck, the cheapest fix.
5. Run `lil-check cc-w01-m1`.

## Your variation

A colleague says a new laptop with "16 cores and a 2 TB hard disk" will be fastest for the office. What do you ask or recommend before buying, and why?

## Check

Answer the questions in this Mission's check.

## Workplace note

IT teams decide upgrades from evidence: inventory data, monitoring and measured symptoms. "It's slow" is the start of a ticket, not a diagnosis. Being the person who brings numbers saves money and builds trust.
