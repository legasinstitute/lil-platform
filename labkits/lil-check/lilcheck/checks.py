"""Lab checks. Each returns a Report. Checks read files only; they never upload anything."""
import csv
import re

from .paths import lil_home, load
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


CHECKS = {"w02-m1": w02_m1, "w05-m3": w05_m3}
