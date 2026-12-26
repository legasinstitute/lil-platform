---
id: m0-set-up-your-machine
lang: en
title: "Set up your machine for Security Operations"
minutes: 90
outcomes:
  - "Install and verify every tool this course needs from official sources."
  - "Configure the tools (and Linux lab and Python environment where needed)."
  - "Pass lil-check setup-check before week 1."
kit: "lil-labkit"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Before your first day

Before week 1, set up your machine so every lab works the first time. Do it once, carefully, and check it with one command. If anything fails, the troubleshooting table and the course community will help; do not start week 1 with a broken setup.

## Concept

**What you install and why**

| Tool | Used for |
|---|---|
| LIL Lab Kit (Essentials) | practice files and automatic checks |
| Git | version control |
| Python 3.12 or newer | scripts and data work |
| VSCodium | code editor (open-source build of VS Code) |
| Ubuntu on WSL (Windows only) | Linux lab |
| Linux command-line tools | Computing Core weeks 1-4 and 9 |
| Python packages for Computing Core | tests and HTTP |
| Python packages for Security Operations | log analysis, notebooks and plots |
| DuckDB command-line tool | SQL over log files |
| Wireshark and tshark | packet analysis |
| sigma-cli | validate and convert Sigma detection rules |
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
winget install --id Git.Git -e
winget install --id Python.Python.3.13 -e
winget install --id VSCodium.VSCodium -e
winget install --id DuckDB.cli -e
winget install --id WiresharkFoundation.Wireshark -e
```

**Ubuntu** (Terminal):

```bash
sudo apt update
sudo apt install -y git
sudo apt install -y python3 python3-venv python3-pip pipx
sudo snap install codium --classic
sudo apt install -y curl openssl age dnsutils sysstat tree htop shellcheck sqlite3 acl
sudo apt install -y wireshark tshark
```

**macOS** (Terminal, with Homebrew from brew.sh):

```bash
brew install git
brew install python@3.13 pipx
brew install --cask vscodium
brew install curl openssl age bind htop shellcheck sqlite tree
brew install duckdb
brew install --cask wireshark
```

- **Ubuntu on WSL (Windows only)** (windows): Administrator PowerShell: wsl --install -d Ubuntu-24.04, restart, create a Linux user
- **Linux command-line tools** (note): Install inside Ubuntu (WSL, VM or desktop)
- **Python packages for Computing Core** (note): Inside a virtual environment: python3 -m venv ~/lil-venv, then activate it (Windows: ~/lil-venv/Scripts/Activate.ps1; Linux/macOS: source ~/lil-venv/bin/activate)
- **Python packages for Security Operations** (note): Inside the same virtual environment as Computing Core, or a new one
- **sigma-cli** (note): pipx install sigma-cli==4.2.0, then: sigma plugin install splunk (or elasticsearch, kusto) for conversion
- **GitHub account** (web): Create a free account at github.com, turn on two-factor authentication, then: gh auth login (GitHub CLI: winget GitHub.cli, apt gh, brew gh) or set up an SSH key

### Linux lab (Windows learners)

1. Open PowerShell **as administrator** and run `wsl --install -d Ubuntu-24.04`. Restart when asked.
2. Ubuntu opens and asks for a new Linux username and password (not your Windows password; store it in your password manager).
3. In Ubuntu: `sudo apt update && sudo apt upgrade -y`, then install the Linux command-line tools listed above **inside Ubuntu**.
4. Install the Lab Kit inside Ubuntu as well (`bash install.sh`), so `lil-check` works there too.

If WSL will not install (older or locked-down machines), use VirtualBox with an Ubuntu 24.04 VM (4 GB RAM to spare).

### Python virtual environment

Keep course packages separate from the system:

```bash
python3 -m venv ~/lil-venv            # Windows: py -m venv $HOME\lil-venv
source ~/lil-venv/bin/activate        # Windows: $HOME\lil-venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Activate it every time you open a new terminal for the course. If PowerShell refuses to run the activation script, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
```bash
# inside the activated virtual environment
python -m pip install pytest==9.2.0 requests==2.34.2
python -m pip install duckdb==2.0.1 pandas==3.1.2 matplotlib==3.11.2 jupyterlab==4.7.0 pytest==9.2.0
```
```bash
pipx ensurepath   # once, then open a new terminal
pipx install sigma-cli==4.2.0
```

### Configure Git

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.org"
git config --global init.defaultBranch main
git config --global core.autocrlf input     # Windows users: use 'true'
```

### 3. Check everything

```bash
lil-check setup-check security-operations
```

It runs each tool's version command and reports PASS, MISSING or TOO OLD with the fix. Save its output as `setup-report.txt` in your LIL folder.

### 4. Tools needed later in the course

**Before S2:** Zeek (optional).

- **Zeek (optional)** (note): Easiest: Docker or Podman with the official zeek/zeek image: docker run --rm -v $PWD:/pcap zeek/zeek zeek -r /pcap/file.pcap. Packages for Ubuntu are published on the openSUSE Build Service (security:zeek).

**Before S3:** MITRE ATT&CK Navigator.

- **MITRE ATT&CK Navigator** (web): Use the hosted Navigator at mitre-attack.github.io/attack-navigator, or open the offline copy shipped in the SOC kit

**Optional:** Wazuh (optional stretch, 8 GB RAM): Import the official Wazuh OVA into VirtualBox; never required by the course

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
