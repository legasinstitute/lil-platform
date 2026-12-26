---
id: m1-meet-your-laptop
lang: en
title: "Meet your laptop"
minutes: 150
outcomes:
  - "Name the main parts of a laptop and say what each one does."
  - "Read a processor name, memory, storage type and OS, and judge what work the machine can handle."
  - "Pull the real specs from the machine itself, from the settings screen and from the command line."
  - "Fill in a hardware asset-register record the way an IT team does, with every unit and a fitness decision."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Mariama Kamara, Office Manager, KFL Freetown
**To:** You
**Subject:** Add this laptop to the asset register

Welcome to the team. Every device KFL owns has one row in our **asset register** — the single list that says what the machine is, who holds it, where it is and what state it is in. Auditors, finance and the IT lead all read from it. Before IT hands anyone a laptop we fill that row in, so we know what work the machine can take and when it must be replaced.

Please record the laptop you are using: what is inside it, whether it can run the software we are standardising on, and what you would upgrade first. Send it back to me by the end of today.

Mariama

## Concept — a laptop is a small team of parts

You do not need to open the case. You need to know what each part does and where to read it.

**The processor (CPU)** does the thinking. Every click, keystroke and video frame is work for the processor. Two numbers describe it: **cores** (how many jobs it can do at once) and **clock speed** in gigahertz, GHz (how fast each core runs). A modern CPU also runs two **threads** per core, so an "8-core" chip often shows "16 logical processors".

**Memory (RAM)** is the desk you work on. Everything open right now — every program, browser tab and document — sits in memory. More memory means more open at once without slowing down. It is measured in gigabytes, GB. **When the power goes off, memory is emptied.** This is why work you have not saved is lost in a power cut.

**Storage (SSD, eMMC or hard disk)** is the filing cabinet. Your files, programs and the operating system live here and stay when the power is off. The *type* matters as much as the size — more on that below.

**The operating system (OS)** is the manager that makes the parts work together and gives you the desktop, windows and settings. Windows, Linux and macOS are operating systems; each has a **version** that decides which software and security updates it can run.

**Battery and charger** keep it running. Batteries wear with age and charge cycles, so the register records battery health, not just percentage.

**Ports** are the sockets on the sides: USB-A and USB-C for drives and accessories, HDMI or USB-C for a projector or second screen, the headphone socket, the charging port. USB-C often does several jobs at once (data, display and charging).

**Wi-Fi and Bluetooth** connect without cables — Wi-Fi to the network and internet, Bluetooth to nearby devices such as headphones.

The work-day picture: you take a file out of the cabinet (storage), lay it on your desk (memory), and do the work yourself (processor). A small desk means you keep putting things back and fetching them again — that is exactly why a machine with little RAM feels slow with many tabs open.

**Interactive:** Meet your laptop. Open one letter and follow it through the machine. Then you know what each part does.

## Read the specs like a pro

A sticker that says *"Intel, 4 GB, 128 GB"* is not enough. Here is how an IT buyer actually reads a machine.

**The processor name is a code you can decode.** An Intel name has five parts — brand, tier, generation, model number, suffix. Take **Intel Core i5-1235U**: brand *Core*, tier *i5*, the first digits after the tier are the **generation** (*12th gen*), then the model number (*35*), then the suffix (*U*). Higher tier (i3 → i5 → i7 → i9) and higher generation generally mean more performance. **Core Ultra** names put the generation as the first digit of the model (Core Ultra 7 **2**58V = 2nd gen). **AMD Ryzen** works the same way: the first digit of the four-digit number is the generation (Ryzen 5 **7**530U = 7th-gen family).

Two traps worth knowing: the **suffix** changes everything — on laptops an **H** chip is a full-power part and a **U** chip is a low-power one, and at the same model number the H can be far faster in real work. And **Celeron, Pentium, Atom and the Intel "N" processors** are entry-level parts with no generation number — fine for a browser and email, slow for heavy multitasking.

**Memory: how much is enough?** For light office work (browser, email, documents) **8 GB** is the realistic floor today; 4 GB will run but struggles once several apps and many tabs are open, because the operating system itself uses a large share. 16 GB is comfortable for heavier work.

**Storage: the type decides the speed.** All of these are measured in GB, but they are not the same machine to use:

| Type | What it is | Rough read speed | Upgradeable? |
|---|---|---|---|
| HDD (spinning disk) | Old mechanical drive | ~100–160 MB/s | sometimes |
| eMMC | Flash soldered to the board, budget laptops | ~150–400 MB/s | no |
| SATA SSD | Standard solid-state drive | ~500–550 MB/s | often |
| NVMe SSD | SSD on a fast PCIe lane | ~3,000–7,000 MB/s | often |

An SSD boots and opens apps several times faster than an HDD or eMMC; **eMMC also slows down badly when it is nearly full**. "M.2" on a spec sheet only describes the slot shape — if it does not say *NVMe* or *PCIe*, assume it is the slower SATA kind. This is why a cheap laptop with eMMC can feel sluggish even with a fast-sounding processor.

**A current baseline to judge against.** Microsoft's published minimum to *run* Windows 11 is a 1 GHz, 2-core 64-bit CPU on its approved list, **4 GB RAM**, **64 GB storage**, plus TPM 2.0, UEFI and Secure Boot. That is the floor to install; for comfortable daily work, aim higher (8 GB RAM, 256 GB SSD). Note the context: **Microsoft ended support for Windows 10 in October 2025**, so machines that cannot meet the Windows 11 requirements are now a replacement decision, not just an upgrade one.

## Watch it done — the screen and the command line

Mariama records specs two ways: the settings screen (quick, for one machine) and the command line (exact, copy-pasteable, and what IT uses to inventory many machines at once).

**Windows 11 — settings screen**
1. Press the Windows key, type `About`, open **About your PC**.
2. Read **Processor**, **Installed RAM**, **System type** (64-bit).
3. **Settings → System → Storage** for total and free space.

**Windows 11 — command line (Command Prompt or PowerShell)**
- `systeminfo` prints OS version, BIOS, processor and memory in one block.
- `Get-ComputerInfo` (PowerShell 5.1+) returns a full consolidated object; save it with `Get-ComputerInfo | Out-File ComputerInfo.txt`.
- For free disk space exactly: `Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3"`.

**Ubuntu Linux — settings screen:** **Settings → About** shows Processor, Memory, Disk Capacity and OS Name.

**Ubuntu Linux — command line** (these come with the system; `lshw`/`inxi` install with `sudo apt install lshw inxi`):
- `lscpu` — processor model, cores, threads and architecture.
- `free -h` — memory, in human-readable GB.
- `lsblk` — the disks and their sizes.
- `cat /etc/os-release` — the OS name and version.
- `inxi -Fxz` — a full one-screen summary with identifying data masked; or `sudo lshw -short` for everything.

She copies each value into the register **with its unit**, exactly as reported.

## Lab

Use your own computer. (Phone only today? Do the phone part in **Settings → About phone** and finish the laptop row at a LIL lab day.)

1. Open `kfl-laptop-checklist` from this lesson's files.
2. Pull the specs **from the command line** (not just the About screen): processor name, cores/threads, RAM (GB), storage type and size (GB), free space (GB), OS and version. Save the raw command output into `Documents/LIL` as proof.
3. **Decode the processor name**: write its tier, generation and suffix in plain words.
4. List every visible port.
5. Record battery: Windows — hover the battery icon; Ubuntu — **Settings → Power**. Note percentage and charging state.
6. Fill the fitness field: *Can this machine run the LIL Workstation?* (minimum **8 GB RAM and 20 GB free**). If not, name the single upgrade that fixes it.
7. Save the completed record in `Documents/LIL`. You reuse this folder all course.

## Your variation

A second laptop is going to a new driver supervisor, Abdul. Its sticker reads: **Intel Celeron N4020, 2 cores, 2 GB RAM, 64 GB eMMC, 12 GB free.** Fill in a second asset record from that. In one sentence to Mariama, decode what *Celeron N4020* tells you, say whether it meets the LIL Workstation minimum, and name what you would replace or upgrade first — and why the eMMC matters, not just the RAM.

## Check

Answer this Mission's check questions. Try as many times as you like.

## Task

Complete the graded task: produce one correct asset-register row for your machine, with the command-line proof attached and a defensible fitness decision. This is the deliverable Mariama asked for.

## Workplace note

The register you just filled is the backbone of **IT asset management (ITAM)** — the practice standardised in **ISO/IEC 19770-1**, run as a plan-do-check-act cycle across the asset's whole life: *planning → acquisition → deployment → operation → maintenance → retirement and disposal*. Real registers carry more than specs: a unique **Asset ID** (never reused), serial number, assigned person, department or cost centre, location, purchase date and cost, warranty end, encryption status, and current status (active, in storage, offboarded, disposed). Finance reconciles depreciation against that same serial-level record, which is why one wrong unit — "4" instead of "4 GB", memory confused with storage — can throw off an audit.

One distinction professionals make: a **discovery tool** (the agent on the machine) tells you *"is it alive and what is on it right now"*; the **register** tells you *who owns it, what it cost and where it is in its life*. A healthy IT team reconciles the two every month and reports the match rate. You have just produced the human half of one such record — accurately, with units, from the machine itself.
