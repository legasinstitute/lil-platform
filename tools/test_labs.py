#!/usr/bin/env python3
"""Run the code that learners see, taken from the lesson text itself.

Usage: python3 tools/test_labs.py COURSE [--list | --packages | --only NAME] [--show]

Learners copy programs out of en.md, so this extracts them from en.md too: a fenced block counts as a file when its
first line is a comment "file: NAME" or the line above it says "Save this as `NAME`:". The files go into an empty
folder, and the tests in content/COURSE/labs.yaml run there, each in its own shell.

labs.yaml:   apt: [packages]   tests: [{name, run, contains: [...], timeout: 60, status: 0}]
"FAIL" at the start of any output line always fails the test unless the test sets allow_fail: true.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"(?ms)(?:^Save this as `([^`\n]+)`:\n\n)?^```\w*\n(.*?)^```\s*?$")
HEADER = re.compile(r"\A(?:#!.*\n)?(?:#|//|--|;|<!--|/\*)\s*file:\s*(\S+)")


CONSOLE = re.compile(r"(?ms)^```console[^\n]*\n(.*?)^```[ ]*$")
CD = re.compile(r"(?:^|&&|;)\s*cd\s+([^\s;&|)]+)")


def folders(text):
    """[(position, folder)]: where a learner stands after each block, followed through the cd commands. ~/lil/linux is the top."""
    here, out = Path("."), [(0, Path("."))]
    for m in CONSOLE.finditer(text):
        for line in m[1].splitlines():
            for to in CD.findall(line[2:]) if line.startswith("$ ") and "(cd " not in line else []:
                if to.startswith("~/lil/"):
                    here = Path(*Path(to).parts[3:])
                elif to == "..":
                    here = here.parent
                elif not to.startswith(("/", "~", "-", "$", '"')):
                    here = here / to
        out.append((m.end(), here))
    return out


def lesson_files(course: Path):
    """Every named program in the course: {name: (text, lesson)}. The same name must always hold the same text.
    A lesson with `own_folders: true` in its front matter keeps its files in the folders of the learner, for example
    w04/kfl-stock-server/build.sh, so that several projects may each have a build.sh."""
    found, errors = {}, []
    for md in sorted(course.glob("w*/*/en.md")):
        page = md.read_text(encoding="utf-8")
        places = folders(page) if re.search(r"(?m)\A---\n(?:.*\n)*?own_folders: true$", page) else None
        for m in FENCE.finditer(page):
            head = HEADER.match(m[2])
            name = m[1] or (head and head[1])
            if not name:
                continue
            if places:
                name = str([d for at, d in places if at <= m.start()][-1] / name)
            elif m[1] and name.endswith(".md"):      # every project has its own README.md
                name = f"{md.parent.name}/{name}"
            if m[1] and head and head[1] not in (m[1], Path(m[1]).name) and not name.endswith((".md", "/" + head[1])):
                errors.append(f"{md}: introduced as {m[1]} but the block says {head[1]}")
            if name.startswith("/") or ".." in Path(name).parts:
                errors.append(f"{md}: unsafe file name {name}")
            elif name in found and found[name][0] != m[2]:
                errors.append(f"{md}: {name} differs from the version in {found[name][1]}")
            else:
                found[name] = (m[2], md)
    return found, errors


def syntax_errors(folder: Path, names):
    for n in names:
        p = folder / n
        if p.suffix == ".sh":
            r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        elif p.suffix == ".py":
            r = subprocess.run([sys.executable, "-c", "import sys;compile(open(sys.argv[1]).read(),sys.argv[1],'exec')", str(p)],
                               capture_output=True, text=True)
        else:
            continue
        if r.returncode:
            yield f"{n}: {r.stderr.strip().splitlines()[-1]}"


def run_test(t, folder: Path):
    with tempfile.TemporaryFile("w+") as out:           # a file, not a pipe: labs leave servers running in the background
        try:
            code = subprocess.run(["bash", "-c", t["run"]], cwd=folder, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=subprocess.STDOUT, timeout=t.get("timeout", 60)).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
        out.seek(0)
        text = out.read()
    problems = [] if code == t.get("status", 0) else [f"exit {code}, wanted {t.get('status', 0)}"]
    problems += [f"output does not contain {c!r}" for c in t.get("contains", []) if c not in text]
    if not t.get("allow_fail") and re.search(r"(?m)^FAIL", text):
        problems.append("the lab reported FAIL")
    return problems, text


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    course = ROOT / "content" / args[0]
    spec = yaml.safe_load((course / "labs.yaml").read_text(encoding="utf-8"))
    if "--packages" in sys.argv:
        print(" ".join(spec.get("apt", [])))
        return 0
    files, errors = lesson_files(course)
    if "--list" in sys.argv:
        print("\n".join(f"{n:24} {md.parent.relative_to(course)}" for n, (_, md) in files.items()))
        return bool(errors)
    only = args[1] if "--only" in sys.argv else None
    folder = Path(tempfile.mkdtemp(prefix="labs-"))
    folder.chmod(0o755)
    for n, (text, _) in files.items():
        (folder / n).parent.mkdir(parents=True, exist_ok=True)
        (folder / n).write_text(text, encoding="utf-8")
    errors += list(syntax_errors(folder, files))
    ran = 0
    for t in spec.get("tests", []):
        if only and t["name"] != only:
            continue
        ran += 1
        problems, text = run_test(t, folder)
        print(f"{'ok  ' if not problems else 'FAIL'}  {t['name']}", flush=True)
        if problems or "--show" in sys.argv:
            print("\n".join("        " + x for x in problems + text.rstrip().splitlines()), flush=True)
        errors += [f"{t['name']}: {p}" for p in problems]
    used = " ".join(t["run"] for t in spec.get("tests", [])) + " ".join(text for text, _ in files.values())
    untested = [n for n in files if n not in used and Path(n).stem not in used]
    if untested and not only:
        print("not run by any test:", ", ".join(untested))
    for e in errors:
        print("ERROR", e)
    print(f"{len(files)} files from the lessons, {ran} tests, {len(errors)} error(s)")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
