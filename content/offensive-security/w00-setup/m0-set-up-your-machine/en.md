---
id: m0-set-up-your-machine
lang: en
title: "Set up your machine for Offensive Security"
minutes: 90
outcomes:
  - "Install and verify every tool this course needs from official sources."
  - "Configure the tools (and Linux lab and Python environment where needed)."
  - "Pass lil-check setup-check before week 1."
kit: "lil-labkit"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---

## Ticket

**From:** Mustapha Sesay
**Subject:** Before your first day

Before week 1, set up your machine so every lab works the first time. Do it once, carefully, and check it with one command. If anything fails, the troubleshooting table and the course community will help; do not start week 1 with a broken setup.

## Concept

**What you install and why**

| Tool | Used for |
|---|---|
| LIL Lab Kit (Essentials) | practice files and automatic checks |
| Ubuntu on WSL (Windows only) | Linux lab |
| Firefox | web browser for labs and LIL |
| VSCodium | code editor (open-source build of VS Code) |
| Git | version control |
| Linux command-line tools | Computing Core weeks 1-4 and 9 |
| GitHub account | pushing repositories and pull requests |

**Minimum machine:** 4 GB RAM, 20 GB free disk, Windows 10/11, Ubuntu 22.04 or newer, or macOS 13 or newer. Phones can read lessons but cannot do the labs.

**Install only from official sources**: the operating system's package manager (winget, apt, Homebrew) or the publisher's own site, never from adverts or file-sharing links (Digital Essentials Week 6).

**Data cost**: the Lab Kit is small (under 1 MB on Linux and macOS, about 12 MB on Windows), but some tools are large (LibreOffice is about 350 MB). On limited data, install over Wi-Fi.

**Step-by-step page with download buttons:** https://legasinstitute.com/setup.html (also linked from your LIL dashboard before each course).

**Your course book and project kit:** download both from https://legasinstitute.com/library.html. The book (PDF for print, EPUB for phones) holds every lesson, so you can study with no connection. The kit holds your workbook, progress tracker and portfolio templates.

## Lab

### 1. Install the Lab Kit

- **Windows:** Download https://legasinstitute.com/downloads/lil-labkit-windows-x64.zip, check its SHA-256 against legasinstitute.com/setup.html (PowerShell: Get-FileHash), unzip it, double-click install.cmd
- **Ubuntu:** Download https://legasinstitute.com/downloads/lil-labkit-ubuntu.tar.gz, check it with sha256sum against legasinstitute.com/setup.html, then: tar xzf lil-labkit-ubuntu.tar.gz and bash lil-labkit-*/install.sh
- **macOS:** Use the same Linux kit (lil-labkit-ubuntu.tar.gz): tar xzf, then bash lil-labkit-*/install.sh (needs python3: brew install python)

Then run `lil-check doctor` and `lil-check setup`.

### 2. Install the course tools

**Windows** (PowerShell; accept the prompts):

```powershell
winget install --id Mozilla.Firefox -e
winget install --id VSCodium.VSCodium -e
winget install --id Git.Git -e
```

**Ubuntu** (Terminal):

```bash
sudo apt update
sudo snap install firefox
sudo snap install codium --classic
sudo apt install -y git
sudo apt install -y curl openssl age dnsutils sysstat tree htop shellcheck sqlite3 acl
```

**macOS** (Terminal, with Homebrew from brew.sh):

```bash
brew install --cask firefox
brew install --cask vscodium
brew install git
brew install curl openssl age bind htop shellcheck sqlite tree
```

- **Ubuntu on WSL (Windows only)** (windows): Administrator PowerShell: wsl --install -d Ubuntu-24.04, restart, create a Linux user
- **Linux command-line tools** (note): Install inside Ubuntu (WSL, VM or desktop)
- **GitHub account** (web): Create a free account at github.com, turn on two-factor authentication, then: gh auth login (GitHub CLI: winget GitHub.cli, apt gh, brew gh) or set up an SSH key

### Linux lab (Windows learners)

1. Open PowerShell **as administrator** and run `wsl --install -d Ubuntu-24.04`. Restart when asked.
2. Ubuntu opens and asks for a new Linux username and password (not your Windows password; store it in your password manager).
3. In Ubuntu: `sudo apt update && sudo apt upgrade -y`, then install the Linux command-line tools listed above **inside Ubuntu**.
4. Install the Lab Kit inside Ubuntu as well (`bash install.sh`), so `lil-check` works there too.

If WSL will not install (older or locked-down machines), use VirtualBox with an Ubuntu 24.04 VM (4 GB RAM to spare).

### Configure Git

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.org"
git config --global init.defaultBranch main
git config --global core.autocrlf input     # Windows users: use 'true'
```

### 3. Check everything

```bash
lil-check setup-check offensive-security
```

It runs each tool's version command and reports PASS, MISSING or TOO OLD with the fix. Save its output as `setup-report.txt` in your LIL folder.

### 4. Tools needed later in the course

**Before W02:** Isolated pentest lab (virtualization + Kali + vulnerable targets).

```bash
sudo apt install -y virtualbox; Kali and target VMs on a host-only
```
- **Isolated pentest lab (virtualization + Kali + vulnerable targets)** (Windows): use VirtualBox + Kali + intentionally-vulnerable VMs
- **Isolated pentest lab (virtualization + Kali + vulnerable targets)** (note): Build a host-only (internet-isolated) network. Practise ONLY here, on intentionally-vulnerable targets you own (Metasploitable, VulnHub, a vulnerable web app). Never test any system you are not explicitly authorized to test.

**Before W04:** Nmap (scanner).

```powershell
winget install --id Insecure.Nmap -e
```
```bash
sudo apt install -y nmap
```
- **Nmap (scanner)** (note): Scan ONLY lab targets you own.

**Before W06:** Metasploit Framework (lab validation).

```bash
sudo apt install -y (included in Kali)
```
- **Metasploit Framework (lab validation)** (Windows): use Kali
- **Metasploit Framework (lab validation)** (note): Use ONLY against intentionally-vulnerable targets in your own isolated lab, to validate findings safely. Never against systems you are not authorized to test.

**Before W07:** OWASP ZAP (security testing).

```powershell
winget install --id ZAP.ZAP -e
```
```bash
sudo snap install zaproxy
```
- **OWASP ZAP (security testing)** (note): Used only against the practice KFL portal in your own test environment, never a site you do not own.

## Troubleshooting

| Problem | Fix |
|---|---|
| `winget` not found | Update "App Installer" from the Microsoft Store, then open a new terminal |
| A command is "not recognised" after installing | Close and reopen the terminal (PATH is read at start) |
| `sudo: unable to resolve host` or apt errors | `sudo apt update`; check internet; on WSL run `wsl --shutdown` in PowerShell and reopen |
| No space left | Free space (Digital Essentials Week 1); need 20 GB free |
| Company laptop blocks installs | Ask IT with this list, or use a personal machine |
| Anything else | Post the `lil-check setup-check` output (never passwords) in the course community |

## Check

Answer the questions in this Mission's check.

## Workplace note

New staff in IT roles usually set up their own workstation from a written build list on their first day, exactly like this. Doing it carefully, from official sources, and verifying with a command rather than by eye is a professional habit employers notice.
