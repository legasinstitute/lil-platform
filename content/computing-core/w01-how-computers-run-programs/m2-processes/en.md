---
id: m2-processes
lang: en
title: "Processes and what 'running' means"
minutes: 120
outcomes:
  - "Explain processes, threads and the operating system scheduler."
  - "List, inspect and stop processes from the command line on Windows and Linux."
  - "Tell a normal process from a suspicious one using evidence."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Fan at full speed, nobody using the PC

The accounts PC fan runs at full speed even at lunchtime. Hawa says she "closed everything". Something is still running. Find it from the command line, decide whether it is legitimate, and only then stop it.

## Concept

A **program** is a file on disk. A **process** is a running copy of it: code loaded into memory plus its own state, with a **process ID (PID)**. One program can run as many processes (each browser tab is often its own process). A process contains one or more **threads**, the units the CPU actually runs.

The operating system's **scheduler** shares the CPU cores between all runnable threads, switching many times per second, so dozens of programs appear to run at once.

Every process has an **owner** (the user account it runs as) and a **parent** (the process that started it). **Services** (Windows) and **daemons** (Linux) are background processes that start without a user, such as printing, updates and antivirus.

**Inspecting processes**

| Task | Windows (PowerShell) | Linux |
|---|---|---|
| List | `Get-Process` | `ps aux` |
| Top CPU users | `Get-Process \| Sort-Object CPU -Descending \| Select-Object -First 5` | `ps aux --sort=-%cpu \| head -6` |
| Live view | Task Manager | `top` (q to quit) |
| Where the file lives | `Get-Process name \| Select-Object Path` | `ls -l /proc/PID/exe` |
| Stop | `Stop-Process -Id PID` | `kill PID` (then `kill -9 PID` only if it refuses) |

**Is it suspicious?** Check the **path** (programs in `C:\Windows\System32` or `/usr/bin` are normal; odd names in `AppData\Local\Temp` or `/tmp` are not), the **publisher** (digitally signed by whom?), the **parent**, and whether the name imitates a real one (`svch0st.exe`). Do not kill processes you do not understand on a work machine: record and escalate.

**Visual:** the linked view "The scheduler at work" shows four threads sharing two cores on a timeline; drag a CPU-hungry process in and watch the others wait.

## Watch it done

Kwame on the accounts PC:

```powershell
Get-Process | Sort-Object CPU -Descending | Select-Object -First 5 Name, Id, CPU
Get-Process -Id 4120 | Select-Object Name, Path, StartTime
Get-AuthenticodeSignature (Get-Process -Id 4120).Path | Select-Object Status, SignerCertificate
```

The top process is `pdfconverter-helper.exe`, path `C:\Users\hawa\AppData\Local\Temp\pdfc\`, signature `NotSigned`. Not a Windows component, running from Temp, unsigned. He stops it, records the details, uninstalls the "free PDF converter" Hawa downloaded, and opens a security ticket for a full scan.

## Lab

1. On your own machine, list the five processes using most CPU and the five using most memory. Save the commands and output in `CC/W01/processes.txt`.
2. For three of them, find the file path and the owner, and say what each is for.
3. Solve the "process puzzle" in `CC/W01/process-puzzle.csv` (Lab Kit): 12 invented process records; mark each `normal` or `investigate` with the evidence.
4. Start a harmless busy process (`lil-check busy` runs one for 60 seconds), find it with your tools, and stop it by PID.
5. Run `lil-check cc-w01-m2`.

## Your variation

A colleague wants to kill every process he does not recognise "to speed things up". Explain in three sentences what could go wrong.

## Check

Answer the questions in this Mission's check.

## Workplace note

Endpoint security tools (EDR) watch exactly these facts (path, signer, parent, behaviour) to spot malware. Recording what you saw before you act matters: once a process is killed, evidence disappears.
