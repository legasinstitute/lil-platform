#!/usr/bin/env python3
"""Generate each course's setup mission from labkits/tools.yaml.

Usage: build_setup_missions.py          write files
       build_setup_missions.py --check  fail if generated files are out of date (CI)
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = yaml.safe_load((ROOT / "labkits/tools.yaml").read_text())
TOOLS = MANIFEST["tools"]
TITLES = {"digital-essentials": "Digital Essentials", "online-safety": "Online Safety for Everyone", "ai-for-everyone": "AI for Everyone", "productivity-office": "Productivity and Office Skills", "it-support": "IT Support", "grc-privacy": "GRC and Privacy", "data-analysis": "Data Analysis",
          "computing-core": "Computing Core", "security-operations": "Security Operations", "web-development": "Web Development", "mobile-development": "Mobile App Development", "software-testing": "Software Testing and QA", "data-science-ml": "Data Science and Machine Learning", "ai-engineering": "AI Engineering", "cloud-devops": "Cloud and DevOps", "game-development": "Game Development", "networking": "Networking", "linux-administration": "Linux Administration", "application-security": "Application Security", "digital-forensics": "Digital Forensics", "offensive-security": "Offensive Security", "fintech-payments": "FinTech and Payments", "embedded-iot": "Embedded Systems and IoT", "ui-ux-design": "UI/UX Design", "visual-communication": "Visual Communication and Graphic Design", "digital-marketing": "Digital Marketing", "video-audio": "Video and Audio Production", "technical-writing": "Technical Writing and Documentation", "it-project-product": "IT Project and Product Management"}
# Owner sign-off recorded on the owner's instruction (18 December 2026). New courses stay pending until signed.
SIGNED = '{expert: "Alfred Semion Bockarie", date: 2026-12-18}'
SIGNOFF = {c: SIGNED for c in ("digital-essentials", "online-safety", "ai-for-everyone", "productivity-office", "it-support", "computing-core", "security-operations")}
SIGNED2 = '{expert: "Alfred Semion Bockarie", date: 2026-12-19}'
SIGNOFF.update({c: SIGNED2 for c in ("grc-privacy", "data-analysis")})
SIGNED3 = '{expert: "Alfred Semion Bockarie", date: 2026-12-26}'
SIGNOFF.update({c: SIGNED3 for c in (
    "web-development", "mobile-development", "software-testing", "data-science-ml", "ai-engineering",
    "cloud-devops", "game-development", "networking", "linux-administration", "application-security",
    "digital-forensics", "offensive-security", "fintech-payments", "embedded-iot", "ui-ux-design",
    "visual-communication", "digital-marketing", "video-audio", "technical-writing", "it-project-product")})
FOLDER = {"security-operations": "s0-setup", "it-support": "u0-setup", "grc-privacy": "g0-setup", "data-analysis": "d0-setup"}
GUIDE = {"digital-essentials": "Mariama Kamara", "online-safety": "Ibrahim Sesay",
         "computing-core": "Kwame Mensah", "security-operations": "Wanjiru Kamau",
         "ai-for-everyone": "Fatmata Bangura", "productivity-office": "Mohamed Sesay", "it-support": "Ama Owusu", "grc-privacy": "Ngozi Eze", "data-analysis": "Achieng Otieno",
         "web-development": "Kojo Addai", "mobile-development": "Zainab Turay", "software-testing": "Patrick Koroma", "data-science-ml": "Achieng Otieno", "ai-engineering": "Fatima Sesay", "cloud-devops": "Mohamed Kamara", "game-development": "Ibrahim Conteh", "networking": "Aminata Bangura", "linux-administration": "Sorie Kanu", "application-security": "Hawa Jalloh", "digital-forensics": "Fatmata Koroma", "offensive-security": "Mustapha Sesay", "fintech-payments": "Adama Turay", "embedded-iot": "Alusine Bah", "ui-ux-design": "Mariama Sowe", "visual-communication": "Isatu Mansaray", "digital-marketing": "Kadiatu Koroma", "video-audio": "Sahr Moiwa", "technical-writing": "Nenneh Jalloh", "it-project-product": "Hassan Turay"}


def tool_lines(ids):
    win, apt, brew, pip, pipx, other = [], [], [], [], [], []
    for i in ids:
        t = dict(TOOLS[i])
        for k, system in (("winget", "Windows"), ("brew", "macOS"), ("apt", "Ubuntu")):
            if str(t.get(k, "")).lower().startswith("use "):      # advice, not a package name
                other.append(f"- **{t['name']}** ({system}): {t.pop(k)}")
        if t.get("winget"):
            win.append(f"winget install --id {t['winget']} -e")
        if t.get("apt"):
            a = t["apt"]
            if a.startswith("snap "):
                apt.append(f"sudo {a.split(' (')[0]}")
            elif a.startswith("not packaged"):
                pass
            else:
                apt.append(f"sudo apt install -y {a.split(' (')[0]}")
        if t.get("brew"):
            brew.append(f"brew install {t['brew']}")
        if t.get("pip"):
            pip.append(f"python -m pip install {t['pip']}")
        if t.get("pipx"):
            pipx.append(f"pipx install {t['pipx']}")
        for k in ("windows", "phone", "web", "note"):
            if t.get(k) and not (k == "windows" and i == "labkit-essentials"):
                other.append(f"- **{t['name']}** ({k}): {t[k]}")
    return win, apt, brew, pip, pipx, other


def block(lang, lines):
    return f"```{lang}\n" + "\n".join(lines) + "\n```\n" if lines else ""


def mission(course):
    spec = MANIFEST["courses"][course]
    ids = spec["before_week_1"]
    win, apt, brew, pip, pipx, other = tool_lines([i for i in ids if i != "labkit-essentials"])
    rows = "\n".join(f"| {TOOLS[i]['name']} | {TOOLS[i]['purpose']} |" for i in ids)
    kit = TOOLS["labkit-essentials"]
    later = ""
    for when, tids in spec.get("later", {}).items():
        lw, la, lb, lp, lpx, lo = tool_lines(tids)
        names = ", ".join(TOOLS[t]["name"] for t in tids)
        later += f"\n**Before {when.upper()}:** {names}.\n\n" + block("powershell", lw) + block("bash", la + lp + lpx) + ("\n".join(lo) + "\n" if lo else "")
    if spec.get("optional"):
        later += "\n**Optional:** " + "; ".join(f"{TOOLS[t]['name']}: {TOOLS[t].get('note', '')}" for t in spec["optional"]) + "\n"
    has_python = "python" in ids
    venv = """
### Python virtual environment

Keep course packages separate from the system:

```bash
python3 -m venv ~/lil-venv            # Windows: py -m venv $HOME\\lil-venv
source ~/lil-venv/bin/activate        # Windows: $HOME\\lil-venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
```

Activate it every time you open a new terminal for the course. If PowerShell refuses to run the activation script, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
""" if has_python else ""
    git_cfg = """
### Configure Git

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.org"
git config --global init.defaultBranch main
git config --global core.autocrlf input     # Windows users: use 'true'
```
""" if "git" in ids else ""
    wsl = """
### Linux lab (Windows learners)

1. Open PowerShell **as administrator** and run `wsl --install -d Ubuntu-24.04`. Restart when asked.
2. Ubuntu opens and asks for a new Linux username and password (not your Windows password; store it in your password manager).
3. In Ubuntu: `sudo apt update && sudo apt upgrade -y`, then install the Linux command-line tools listed above **inside Ubuntu**.
4. Install the Lab Kit inside Ubuntu as well (`bash install.sh`), so `lil-check` works there too.

If WSL will not install (older or locked-down machines), use VirtualBox with an Ubuntu 24.04 VM (4 GB RAM to spare).
""" if "wsl" in ids else ""
    pip_lines = block("bash", ["# inside the activated virtual environment"] + pip) if pip else ""
    pipx_lines = block("bash", ["pipx ensurepath   # once, then open a new terminal"] + pipx) if pipx else ""
    body = f"""## Ticket

**From:** {GUIDE[course]}
**Subject:** Before your first day

Before week 1, set up your machine so every lab works the first time. Do it once, carefully, and check it with one command. If anything fails, the troubleshooting table and the course community will help; do not start week 1 with a broken setup.

## Concept

**What you install and why**

| Tool | Used for |
|---|---|
{rows}

**Minimum machine:** 4 GB RAM, 20 GB free disk, Windows 10/11, Ubuntu 22.04 or newer, or macOS 13 or newer. Phones can read lessons but cannot do the labs.

**Install only from official sources**: the operating system's package manager (winget, apt, Homebrew) or the publisher's own site, never from adverts or file-sharing links (Digital Essentials Week 6).

**Data cost**: the Lab Kit is small (under 1 MB on Linux and macOS, about 12 MB on Windows), but some tools are large (LibreOffice is about 350 MB). On limited data, install over Wi-Fi.

**Step-by-step page with download buttons:** https://legasinstitute.com/setup.html (also linked from your LIL dashboard before each course).

**Your course book and project kit:** download both from https://legasinstitute.com/library.html. The book (PDF for print, EPUB for phones) holds every lesson, so you can study with no connection. The kit holds your workbook, progress tracker and portfolio templates.

## Lab

### 1. Install the Lab Kit

- **Windows:** {kit['windows']}
- **Ubuntu:** {kit['ubuntu']}
- **macOS:** {kit['macos']}

Then run `lil-check doctor` and `lil-check setup`.

### 2. Install the course tools

**Windows** (PowerShell; accept the prompts):

{block("powershell", win)}
**Ubuntu** (Terminal):

{block("bash", ["sudo apt update"] + apt)}
**macOS** (Terminal, with Homebrew from brew.sh):

{block("bash", brew)}
{chr(10).join(other)}
{wsl}{venv}{pip_lines}{pipx_lines}{git_cfg}
### 3. Check everything

```bash
lil-check setup-check {course}
```

It runs each tool's version command and reports PASS, MISSING or TOO OLD with the fix. Save its output as `setup-report.txt` in your LIL folder.

### 4. Tools needed later in the course
{later or chr(10) + "None: everything is installed now." + chr(10)}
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
"""
    fm = (f'---\nid: m0-set-up-your-machine\nlang: en\ntitle: "Set up your machine for {TITLES[course]}"\nminutes: 90\n'
          f'outcomes:\n  - "Install and verify every tool this course needs from official sources."\n'
          f'  - "Configure the tools (and Linux lab and Python environment where needed)."\n'
          f'  - "Pass lil-check setup-check before week 1."\n'
          f'kit: "lil-labkit"\nsignoff: {SIGNOFF.get(course, "{expert: pending, date: pending}")}\n---\n\n')
    return fm + body


def files(course):
    folder = ROOT / "content" / course / FOLDER.get(course, "w00-setup")
    m = folder / "m0-set-up-your-machine"
    out = {
        folder / "week.yaml": f"id: {folder.name}\ntitle: {{en: \"Before you start: setup\"}}\nmissions: [m0-set-up-your-machine]\ncheck: none\ngenerated_from: labkits/tools.yaml\n",
        m / "en.md": mission(course),
        m / "lab.yaml": ("files: []\nsteps:\n  - {en: \"Install and check the Lab Kit.\"}\n  - {en: \"Install the course tools for your system.\"}\n"
                         "  - {en: \"Configure Git, the Linux lab and Python where listed.\"}\n  - {en: \"Pass lil-check setup-check and save the report.\"}\n"
                         f"seed_rules: []\nexpected:\n  - \"lil-check setup-check {course} reports PASS for every required tool.\"\nrubric:\n  - {{criterion: \"All required tools installed and verified\", weight: 100}}\n"),
        m / "check.yaml": ("questions:\n  - id: q1\n    type: single\n    prompt: {en: \"Where should you install course tools from?\"}\n"
                           "    options: {en: [\"The package manager or the publisher's own site\", \"Any download link\", \"A friend's USB stick\"]}\n    answer: 0\n"
                           "    feedback: {en: \"Official sources only.\"}\n  - id: q2\n    type: single\n    prompt: {en: \"A tool is 'not recognised' just after installing. First try…\"}\n"
                           "    options: {en: [\"Close and reopen the terminal\", \"Reinstall Windows\", \"Skip the course\"]}\n    answer: 0\n"
                           "    feedback: {en: \"The terminal reads PATH when it starts.\"}\nlicence: CC-BY-SA-4.0\n"),
        m / "sources.yaml": "licence: CC-BY-SA-4.0\nadapted_from: []   # Generated from labkits/tools.yaml.\nverify:\n  - \"winget IDs, apt package names and Homebrew names in labkits/tools.yaml against current repositories.\"\n",
    }
    return out


def main():
    check = "--check" in sys.argv
    stale = []
    for course in MANIFEST["courses"]:
        for path, text in files(course).items():
            if check:
                if not path.is_file() or path.read_text() != text:
                    stale.append(str(path.relative_to(ROOT)))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
    if stale:
        print("out of date, run tools/build_setup_missions.py:\n  " + "\n  ".join(stale))
        return 1
    print(f"setup missions {'checked' if check else 'written'} for {len(MANIFEST['courses'])} courses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
