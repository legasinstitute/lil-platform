---
id: m0-set-up-your-machine
lang: en
title: "Set up your machine for AI Engineering"
minutes: 90
outcomes:
  - "Install and verify every tool this course needs from official sources."
  - "Configure the tools (and Linux lab and Python environment where needed)."
  - "Pass lil-check setup-check before week 1."
kit: "lil-labkit"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---

## Ticket

**From:** Fatima Sesay
**Subject:** Before your first day

Before week 1, set up your machine so every lab works the first time. Do it once, carefully, and check it with one command. If anything fails, the troubleshooting table and the course community will help; do not start week 1 with a broken setup.

## Concept

**What you install and why**

| Tool | Used for |
|---|---|
| LIL Lab Kit (Essentials) | practice files and automatic checks |
| Firefox | web browser for labs and LIL |
| VSCodium | code editor (open-source build of VS Code) |
| Git | version control |
| Python 3.12 or newer | scripts and data work |
| Python AI-engineering packages | building AI apps: local/model clients, embeddings, vector store, RAG, serving, tests |
| Ollama (local open-weight model runtime) | run open-weight language models locally for AI engineering |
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
winget install --id Python.Python.3.13 -e
winget install --id Ollama.Ollama -e
```

**Ubuntu** (Terminal):

```bash
sudo apt update
sudo snap install firefox
sudo snap install codium --classic
sudo apt install -y git
sudo apt install -y python3 python3-venv python3-pip pipx
sudo apt install -y see https://ollama.com/download
```

**macOS** (Terminal, with Homebrew from brew.sh):

```bash
brew install --cask firefox
brew install --cask vscodium
brew install git
brew install python@3.13 pipx
brew install --cask ollama
```

- **Python AI-engineering packages** (note): Inside a virtual environment: python3 -m venv ~/lil-venv, then activate it (Windows: ~/lil-venv/Scripts/Activate.ps1; Linux/macOS: source ~/lil-venv/bin/activate).
- **Ollama (local open-weight model runtime)** (note): After install, pull a small pinned model, e.g. "ollama pull llama3.2:3b". Runs locally; no API key or internet needed once pulled.
- **GitHub account** (web): Create a free account at github.com, turn on two-factor authentication, then: gh auth login (GitHub CLI: winget GitHub.cli, apt gh, brew gh) or set up an SSH key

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
python -m pip install ollama==0.4.7 chromadb==0.6.3 sentence-transformers==3.4.1 fastapi==0.122.0 uvicorn==0.40.0 pydantic==2.11.7 httpx==0.28.1 tiktoken==0.9.0 pytest==8.4.2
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
lil-check setup-check ai-engineering
```

It runs each tool's version command and reports PASS, MISSING or TOO OLD with the fix. Save its output as `setup-report.txt` in your LIL folder.

### 4. Tools needed later in the course

**Before W08:** Docker Engine or Podman.

```powershell
winget install --id Docker.DockerDesktop -e
```
```bash
sudo apt install -y docker.io docker-compose-v2
```
- **Docker Engine or Podman** (note): On Windows, Docker Desktop needs WSL2; Podman Desktop is a lighter alternative. You only need one.

**Before W09:** Python fine-tuning packages (optional, LoRA week).

```bash
python -m pip install transformers==4.57.1 peft==0.17.1 datasets==3.6.0 accelerate==1.10.1
```
- **Python fine-tuning packages (optional, LoRA week)** (note): Optional and only for the fine-tuning week. PyTorch (torch) is installed per your platform from pytorch.org; CPU builds work for the small LoRA demo. Skip if hardware is limited — the week can be done by evaluating a prompted baseline.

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
