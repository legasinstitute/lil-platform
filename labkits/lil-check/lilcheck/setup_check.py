"""lil-check setup-check <course>: verify the course's tools are installed (reads the bundled tools manifest)."""
import re
import shlex
import shutil
import subprocess
import sys

from .paths import load
from .report import Report

WINDOWS = sys.platform == "win32"


def _ver(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def run(course: str) -> Report:
    m = load("tools.json")
    r = Report(f"Setup check: {course}")
    if course not in m["courses"]:
        r.check(False, f"Known course '{course}'", "use one of: " + ", ".join(m["courses"]))
        return r
    spec = m["courses"][course]
    ids = [(i, None) for i in spec["before_week_1"]]
    for when, tids in spec.get("later", {}).items():
        ids += [(i, when) for i in tids if i not in spec["before_week_1"]]
    for i, when in ids:
        t = m["tools"][i]
        def missing(text, hint):
            if when:
                r.info(f"{text} (needed before {when.upper()}; {hint})")
            else:
                r.check(False, text, hint)
        cmd = (t.get("verify_windows") if WINDOWS else None) or t.get("verify")
        if not cmd:
            r.info(f"{t['name']}: check by hand ({t['purpose']})")
            continue
        if WINDOWS and i == "linux-cli":
            r.info(f"{t['name']}: run 'lil-check setup-check {course}' inside Ubuntu (WSL) to check these")
            continue
        args = shlex.split(cmd)
        if WINDOWS and args[0] == "soffice" and not shutil.which("soffice"):
            args[0] = r"C:\Program Files\LibreOffice\program\soffice.com"
        if not shutil.which(args[0]) and not (WINDOWS and args[0].endswith(".com")):
            how = t.get("winget") or t.get("apt") or t.get("pip") or t.get("pipx")
            missing(f"{t['name']}: MISSING", f"install it as shown in the setup mission{' (' + how + ')' if how else ''}")
            continue
        try:
            p = subprocess.run(args, capture_output=True, text=True, timeout=60)
            out = (p.stdout or "") + (p.stderr or "")
        except (OSError, subprocess.TimeoutExpired):
            missing(f"{t['name']}: could not run '{cmd}'", "reinstall it, then open a new terminal")
            continue
        if p.returncode != 0:
            missing(f"{t['name']}: '{cmd}' failed", "reinstall or activate your virtual environment")
            continue
        v = ""
        if t.get("version_re"):
            mm = re.search(t["version_re"], out, re.M)
            v = mm.group(1) if mm else ""
        if t.get("min") and v and _ver(v) < _ver(t["min"]):
            r.check(False, f"{t['name']} {v}: TOO OLD (need {t['min']}+)", "update it with your package manager")
        else:
            r.check(True, f"{t['name']} {v}".strip())
    return r
