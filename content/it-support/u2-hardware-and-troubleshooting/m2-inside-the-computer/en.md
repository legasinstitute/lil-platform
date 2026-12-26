---
id: m2-inside-the-computer
lang: en
title: "Inside the computer"
minutes: 180
outcomes:
  - "Name the main components and what each does."
  - "Read system information on Windows and Linux."
  - "Judge whether a computer meets a job's specification."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Which PCs can run the new accounts software?

Finance is moving to new accounts software. The vendor says each workstation needs at least 4 CPU cores, 8 GB of RAM and an SSD for the system disk. I collected system information from six PCs. Which ones are fine, and which need upgrading?

## Concept

**Main components**
- **CPU (processor)**: does the work. **Cores** work in parallel; **logical processors** (threads) can be double the cores. Specifications count physical cores.
- **RAM (memory)**: fast working space, emptied at power-off. Too little RAM makes everything slow as the system swaps to disk. 1 GB = 1024 MB.
- **Storage**: keeps data. **HDD** (spinning disk, cheap, slow, fragile), **SATA SSD** (much faster), **NVMe SSD** (fastest, on the motherboard), **eMMC** (slow soldered flash in cheap laptops).
- **Motherboard**: connects everything; has the firmware (**UEFI**, older BIOS) that starts the computer.
- **Power supply (PSU)**: converts mains power; its watts must cover all parts.
- **GPU**: graphics, built into the CPU or a separate card.
- **Network**: Ethernet port, Wi-Fi card.

**Reading system information**
- Windows: Settings > System > About; `systeminfo` or `msinfo32`; Task Manager > Performance shows cores, RAM and disk type.
- Linux: `lscpu` (CPUs, cores per socket), `free -h` or `/proc/meminfo` (RAM), `lsblk -d -o NAME,ROTA,SIZE,MODEL` (ROTA=1 means a spinning disk, 0 means solid state), `/etc/os-release`.
- The Lab Kit command `lil-check its-sysinfo` prints a summary of the computer you are using.

**Upgrades**: RAM and storage are usually the cheapest upgrades on desktops; many thin laptops have soldered RAM and eMMC that cannot be upgraded.

**Interactive:** Inside a desktop PC. ACC-02 is slow. Go through its parts and decide whether an upgrade is worth it.

## Watch it done

Ama reads ACC-02: "Intel Core i3-7100, 2 cores, 4 logical processors", "8,192 MB" (8 GB), "HDD 931 GB". It fails on cores and storage: an SSD alone would not be enough; she marks it for replacement. ACC-04 has 6 cores and an SSD but only 4 GB RAM: adding 4 or 8 GB fixes it cheaply.

## Lab

1. Read the six files in `ITS/M2/sysinfo/`.
2. Write `ITS/M2/inventory.csv` with columns `id,cpu_cores,ram_gb,storage_type,meets_spec`: physical cores, RAM rounded to whole GB, `ssd`, `hdd` or `emmc` for the system disk, and `yes` or `no` for the vendor's spec.
3. Run `lil-check its-sysinfo` and find the same facts in your operating system's own tools. Describe your device in `ITS/M2/my-device.md` (40+ words: cores, RAM, storage, operating system, one upgrade you would suggest).
4. Run `lil-check its-m2-m2`.

## Your variation

For each PC that fails, write the cheapest change that would make it pass, or say it should be replaced.

## Check

Answer the questions in this Mission's check.

## Workplace note

Matching hardware to needs, and recommending upgrade or replace, is everyday work for support staff and saves organisations real money.
