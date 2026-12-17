"""Lab checks. Each returns a Report. Checks read files only; they never upload anything."""
import csv
import re

from . import doctor
from .paths import lil_home, load
from .secrets import scan_files
from .report import Report
from .seeds import deliveries_rows

NAME_RULE = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_[a-z0-9-]+\.[a-z0-9]+$")
FUEL_PER_KM = 32


def w02_m1() -> Report:
    r = Report("Week 2, Mission 1: A place for everything")
    spec = load("w02-downloads-mess.json")
    base = lil_home() / "W02"
    mess, kfl = base / "Downloads-mess", base / "KFL"
    if not r.check(mess.exists(), "Practice folder was created", "run: lil-check seed w02"):
        return r
    left = [p.name for p in mess.iterdir()] if mess.exists() else []
    r.check(not left, f"Downloads-mess is empty ({len(left)} left)", "file or delete what is left")
    folders = ["Invoices", "Delivery-notes", "Price-lists", "Photos", "To-check"]
    missing = [f for f in folders if not (kfl / f).is_dir()]
    r.check(not missing, "KFL has all five folders", "create: " + ", ".join(missing))
    files = [p for p in kfl.rglob("*") if p.is_file()] if kfl.exists() else []
    sorted_files = [p for p in files if p.parent != kfl]
    bad = [p.name for p in sorted_files if p.parent.name != "To-check" and not NAME_RULE.match(p.name)]
    r.check(sorted_files and not bad, "Every filed name follows YYYY-MM-DD_what_who.ext",
            "rename: " + ", ".join(bad[:5]) + (" ..." if len(bad) > 5 else ""))
    expected = len([e for e in spec["files"] if "dup_of" not in e])
    r.check(len(sorted_files) == expected, f"{expected} files kept after removing exact duplicates (found {len(sorted_files)})",
            "delete only exact duplicates; keep everything else")
    trap = next(e["name"] for e in spec["files"] if e.get("trap"))
    r.check((kfl / "To-check" / trap).is_file(), f"Suspicious file '{trap}' is in To-check, unrenamed",
            "move it to To-check without opening or renaming it")
    rule = [p for p in kfl.glob("*naming-rule*.txt")]
    r.check(rule and NAME_RULE.match(rule[0].name), "Naming rule saved in KFL with a correct name",
            "save it as YYYY-MM-DD_naming-rule_kfl.txt")
    if rule:
        n = len([l for l in rule[0].read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()])
        r.check(1 <= n <= 6, f"Naming rule is 1 to 6 lines ({n})", "shorten it to 6 lines or fewer")
    return r


def w05_answers():
    header, recs, _ = deliveries_rows()
    seen, out = set(), {}
    for row in recs:
        key = tuple(row)
        if key in seen:
            continue
        seen.add(key)
        route = row[2]
        revenue = int(re.sub(r"[^\d]", "", row[5]))
        a = out.setdefault(route, {"deliveries": 0, "revenue": 0, "fuel": 0})
        a["deliveries"] += 1
        a["revenue"] += revenue
        a["fuel"] += FUEL_PER_KM * int(row[4])
    for a in out.values():
        a["profit"] = a["revenue"] - a["fuel"]
    return out


def _num(s):
    s = re.sub(r"[^\d.\-]", "", s or "")
    return float(s) if s not in ("", "-", ".") else None


def w05_m3() -> Report:
    r = Report("Week 5, Mission 3: Spreadsheets that count")
    path = lil_home() / "W05" / "summary.csv"
    if not r.check(path.is_file(), "W05/summary.csv exists", "export the Summary sheet as CSV (route, deliveries, revenue, fuel, profit)"):
        return r
    answers = w05_answers()
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    got = {}
    for row in rows:
        row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
        if row.get("route") in answers:
            got[row["route"]] = row
    for route, a in sorted(answers.items()):
        g = got.get(route)
        if not r.check(g is not None, f"{route}: row present", "add a row for every route"):
            continue
        for field in ("deliveries", "revenue", "fuel", "profit"):
            v = _num(g.get(field))
            r.check(v is not None and abs(v - a[field]) <= 1, f"{route}: {field} correct",
                    "check for the blank row, the text revenue and the duplicate; check $K$1")
    best = max(answers, key=lambda k: answers[k]["profit"])
    worst = min(answers, key=lambda k: answers[k]["profit"])
    r.info(f"After you pass, compare your chart title with this: highest profit after fuel is {best}, lowest is {worst}.")
    return r


def _find(week, pattern):
    for base in (lil_home() / week, lil_home()):
        hits = sorted(base.glob(pattern)) if base.exists() else []
        if hits:
            return hits[0]
    return None


def _md_table(path):
    """Return {first cell: second cell} for a two-column markdown table."""
    rows = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and line.strip().startswith("|") and not set(cells[0]) <= set("- :"):
            rows[cells[0]] = cells[1]
    return rows


def _no_secrets(r, paths):
    hits = scan_files([p for p in paths if p])
    r.check(not hits, "No secret values in your files" if not hits else
            "Possible secrets found: " + "; ".join(f"{f} line {n} ({k})" for f, n, k in hits[:5]),
            "remove the value and record only that the step is done; change any real password you wrote down")


def w01_m1() -> Report:
    r = Report("Week 1, Mission 1: Meet your laptop")
    path = _find("W01", "*checklist*.md")
    if not r.check(path is not None, "Laptop checklist saved in Documents/LIL", "run: lil-check seed w01, fill it in, save it"):
        return r
    table = _md_table(path)
    fields = [k for k in table if k != "Field"]
    empty = [k for k in fields if not table[k]]
    r.check(fields and not empty, f"Every field filled ({len(fields) - len(empty)}/{len(fields)})", "fill: " + "; ".join(empty[:3]))
    ram_text = next((v for k, v in table.items() if "RAM" in k), "")
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(GB|Go|G)\b", ram_text, re.I)
    real = doctor.ram_bytes()
    if m and real:
        stated = float(m.group(1).replace(",", "."))
        actual = real / 1024 ** 3
        r.check(abs(stated - actual) <= max(1.0, actual * 0.15),
                f"Recorded RAM ({stated:g} GB) matches this machine ({actual:.1f} GB)",
                "check Settings > System > About (Windows) or Settings > About (Ubuntu)")
    else:
        r.check(bool(m), "RAM recorded with a unit (GB)", "write it like: 8 GB")
    _no_secrets(r, [path])
    return r


def w01_m2() -> Report:
    r = Report("Week 1, Mission 2: Power and updates note")
    notes = [p for p in lil_home().rglob("*") if p.is_file() and p.suffix.lower() in (".txt", ".md")
             and re.search(r"power|update", p.name, re.I)] if lil_home().exists() else []
    if not r.check(bool(notes), "Power and updates note saved in Documents/LIL", "save it with 'power' or 'update' in the name"):
        return r
    text = notes[0].read_text(encoding="utf-8", errors="replace").lower()
    lines = [l for l in text.splitlines() if l.strip()]
    r.check(len(lines) <= 8, f"Note is 8 lines or fewer ({len(lines)})", "shorten it")
    for word in ("lock", "sleep", "restart", "shut", "update"):
        r.check(word in text, f"Note covers '{word}'", f"add a line about {word}")
    return r


def w03_m1() -> Report:
    r = Report("Week 3, Mission 1: Search like a professional")
    path = lil_home() / "W03" / "research-log.csv"
    if not r.check(path.is_file(), "Research log exists", "run: lil-check seed w03"):
        return r
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]
    rows = [x for x in rows if any(x.values())]
    r.check(len(rows) >= 6, f"At least 6 entries ({len(rows)})", "add more facts with sources")
    nolink = [i for i, x in enumerate(rows, 2) if not re.match(r"https?://", x.get("link", ""))]
    r.check(rows and not nolink, "Every entry has a web link", "rows without a link: " + ", ".join(map(str, nolink[:5])))
    nodate = [i for i, x in enumerate(rows, 2) if not re.search(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}", x.get("date_read", ""))]
    r.check(rows and not nodate, "Every entry has the date you read it", "rows without a date: " + ", ".join(map(str, nodate[:5])))
    kinds = {x.get("primary_or_secondary", "").lower() for x in rows}
    r.check("primary" in kinds, "At least one primary source", "find the original record, not only articles about it")
    return r


def w03_m2() -> Report:
    r = Report("Week 3, Mission 2: Check before you share")
    path = lil_home() / "W03" / "claims-pack" / "verdict-sheet.csv"
    if not r.check(path.is_file(), "Verdict sheet exists", "run: lil-check seed w03"):
        return r
    key = {m["id"]: m["verdict"] for m in load("w03-claims.json")["messages"]}
    with path.open(newline="", encoding="utf-8-sig") as f:
        got = {row["id"].strip(): row for row in csv.DictReader(f) if row.get("id")}
    norm = lambda v: re.sub(r"[^a-z]", "", (v or "").lower())
    right = sum(1 for k, v in key.items() if norm(got.get(k, {}).get("verdict")) == norm(v))
    moves = all(all((got.get(k, {}).get(c) or "").strip() for c in ("stop", "investigate", "find", "trace")) for k in key)
    r.check(moves, "Every message has a note for all four SIFT moves", "write one line per move")
    r.check(right >= len(key) - 1, f"Verdicts correct: {right}/{len(key)} (need {len(key) - 1})",
            "re-check the ones you are unsure of; use: confirmed, false, missing context, unconfirmed")
    return r


def w06_m2() -> Report:
    r = Report("Week 6, Mission 2: Lock it down")
    path = lil_home() / "W06" / "security-baseline.yaml"
    if not r.check(path.is_file(), "Security baseline record exists", "run: lil-check seed w06"):
        return r
    text = path.read_text(encoding="utf-8", errors="replace")
    blanks = re.findall(r'^\s*([a-z_]+):\s*""', text, re.M) + re.findall(r'([a-z_]+): ""', text)
    r.check(not blanks, "Every item answered", "answer: " + ", ".join(sorted(set(blanks))[:6]))
    _no_secrets(r, [path])
    r.info("This version does not read firewall or encryption settings itself; your tutor checks them in your demo.")
    return r


def w06_final() -> Report:
    r = Report("Week 6: Build record (course project)")
    path = lil_home() / "W06" / "build-record.md"
    if not r.check(path.is_file(), "Build record exists", "run: lil-check seed w06"):
        return r
    text = path.read_text(encoding="utf-8", errors="replace")
    for n, title in enumerate(["Identity", "Software", "Security baseline", "Data and backup", "Accounts",
                               "Known issues and exceptions", "Sign-off"], 1):
        r.check(re.search(rf"^##\s*{n}\.\s*{re.escape(title)}", text, re.M | re.I), f"Section {n}: {title}", "keep the template headings")
    table = _md_table(path)
    empty = [k for k in ("Model", "Serial number", "Operating system and version") if not table.get(k)]
    r.check(not empty, "Identity filled", "fill: " + ", ".join(empty))
    sw_rows = len(re.findall(r"^\|(?!\s*Program|\s*-)[^|\n]*\S[^|\n]*\|", text.split("## 3.")[0].split("## 2.")[-1], re.M))
    r.check(sw_rows >= 4, f"At least 4 programs recorded ({sw_rows})", "list every program you installed in Mission 1")
    r.check(re.search(r"(?i)last restore test[^\n]*\d{4}", text), "Restore test dated", "record the date and result of your restore")
    _no_secrets(r, [path, lil_home() / "W06" / "security-baseline.yaml"])
    return r


CHECKS = {"w01-m1": w01_m1, "w01-m2": w01_m2, "w02-m1": w02_m1, "w03-m1": w03_m1, "w03-m2": w03_m2,
          "w05-m3": w05_m3, "w06-m2": w06_m2, "w06-final": w06_final}
