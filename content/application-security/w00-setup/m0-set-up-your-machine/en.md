---
id: m0-set-up-your-machine
lang: en
title: "Set up your machine for Application Security"
minutes: 90
outcomes:
  - "Install and verify every tool this course needs from official sources."
  - "Configure the tools (and Linux lab and Python environment where needed)."
  - "Pass lil-check setup-check before week 1."
kit: "lil-labkit"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---

## Ticket

**From:** Hawa Jalloh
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
| Node.js (LTS) and npm | run JavaScript outside the browser; build React and Node servers |
| Docker Engine or Podman | containers and the CI/CD week |
| GitHub account | pushing repositories and pull requests |
| Deliberately-vulnerable practice app (e.g. OWASP Juice Shop) | a safe target to find and fix vulnerabilities on |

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
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Docker.DockerDesktop -e
winget install --id via Docker Desktop -e
```

**Ubuntu** (Terminal):

```bash
sudo apt update
sudo snap install firefox
sudo snap install codium --classic
sudo apt install -y git
sudo apt install -y nodejs npm
sudo apt install -y docker.io docker-compose-v2
sudo apt install -y run via Docker: docker run --rm -p 3000:3000 bkimminich/juice-shop
```

**macOS** (Terminal, with Homebrew from brew.sh):

```bash
brew install --cask firefox
brew install --cask vscodium
brew install git
brew install node
brew install --cask docker
brew install via Docker
```

- **Ubuntu on WSL (Windows only)** (windows): Administrator PowerShell: wsl --install -d Ubuntu-24.04, restart, create a Linux user
- **Docker Engine or Podman** (note): On Windows, Docker Desktop needs WSL2; Podman Desktop is a lighter alternative. You only need one.
- **GitHub account** (web): Create a free account at github.com, turn on two-factor authentication, then: gh auth login (GitHub CLI: winget GitHub.cli, apt gh, brew gh) or set up an SSH key
- **Deliberately-vulnerable practice app (e.g. OWASP Juice Shop)** (note): A learning app designed to be vulnerable, run locally and under your control — the safe target for all find-and-fix work. Never practise on systems you do not own.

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
lil-check setup-check application-security
```

It runs each tool's version command and reports PASS, MISSING or TOO OLD with the fix. Save its output as `setup-report.txt` in your LIL folder.

### 4. Tools needed later in the course

**Before W07:** OWASP Dependency-Check (SCA).

```bash
sudo apt install -y see https://owasp.org/www-project-dependency-check/
```
- **OWASP Dependency-Check (SCA)** (Windows): use the release zip
- **OWASP Dependency-Check (SCA)** (note): Software composition analysis against vulnerability databases. Used in the dependencies week. Dependabot (GitHub) is a hosted alternative.

**Before W08:** OWASP ZAP (security testing).

```powershell
winget install --id ZAP.ZAP -e
```
```bash
sudo snap install zaproxy
```
- **OWASP ZAP (security testing)** (note): Used only against the practice KFL portal in your own test environment, never a site you do not own.

**Before W06:** gitleaks (secret scanner).

```powershell
winget install --id Gitleaks.Gitleaks -e
```
```bash
sudo apt install -y see https://github.com/gitleaks/gitleaks/releases
```
- **gitleaks (secret scanner)** (note): Scans code and history for committed secrets. Used in the secrets and testing weeks.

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
