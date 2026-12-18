---
id: m3-watching-your-system
lang: en
title: "Watching your own system"
minutes: 120
outcomes:
  - "Use Task Manager, Resource Monitor, top and htop to read CPU, memory, disk and network load."
  - "Record a short baseline of a healthy machine."
  - "Compare live readings with the baseline to diagnose a problem."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** What is "normal" for our machines?

Every time someone says a PC is slow, we have no idea what "normal" looks like for that machine. This week, build a baseline: what a healthy KFL laptop does at rest and under typical work. Then we can compare.

## Concept

**Monitoring tools**

- **Windows:** Task Manager (**Ctrl + Shift + Esc**), tabs **Processes** and **Performance**; **Resource Monitor** (`resmon`) shows which process uses disk and network; `Get-Counter` reads performance counters from PowerShell.
- **Linux:** `top` or `htop` (CPU, memory, load per process), `free -h` (memory and swap), `df -h` (disk space), `iostat` (disk activity, from the `sysstat` package), `uptime` (load average).

**What to read**

- **CPU %** overall and per process; on Linux, the **load average** (runnable processes averaged over 1, 5 and 15 minutes; compare with the number of cores).
- **Memory**: used, available, and **swap in use** (rising swap means pressure).
- **Disk**: free space (below about 10% free causes problems) and **active time** or utilisation.
- **Network**: throughput while idle should be low; constant high upload while idle deserves a look.

**A baseline** is a short record of normal values: at idle, and during a typical task, with the date and what was open. Without it, "high" has no meaning.

**Visual:** the linked view "Read the dashboard" shows a Task Manager screen and an htop screen side by side; hover over any number to see what it means and what is normal.

## Watch it done

Kwame records a baseline on Ubuntu with a small script:

```bash
date; uptime; free -h | grep -E 'Mem|Swap'; df -h / | tail -1
top -b -n 1 | head -15
```

He runs it at idle and again with the browser, delivery app and spreadsheet open, saving both to a file. Load average 0.3 at idle on 4 cores, 1.8 at work; swap 0 B; disk 61% used. That is "normal" for this model.

## Lab

1. Record a baseline of your machine at idle and during typical work (browser, office app, LIL course open). Save it as `CC/W01/baseline.md` with date, what was open, CPU, memory, swap, disk free, and the commands or screens used.
2. Run `lil-check busy --memory` for 60 seconds (it uses about 500 MB of RAM and one core) and record what changed in your tools.
3. Diagnose the three dashboard screenshots in `CC/W01/dashboards/` (Lab Kit; open `d1.svg` to `d3.svg` in your browser, or read the text versions `d1.txt` to `d3.txt`): name the problem and the evidence.
4. Run `lil-check cc-w01-m3`.

## Your variation

Kwame asks for a one-line health check he can run on any Linux server. Write it and explain each part.

## Check

Answer the questions in this Mission's check.

## Workplace note

Production systems are monitored continuously (with tools such as Prometheus and Grafana, or a cloud provider's monitoring) against baselines and alert thresholds. The habit you built here (measure, record normal, compare) is the same one site reliability and security teams use.
