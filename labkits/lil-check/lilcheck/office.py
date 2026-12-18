"""Productivity and Office Skills: practice files and checks. Files live in Documents/LIL/OFFICE/W0n.
Learners work in LibreOffice and save OpenDocument files (.odt, .ods, .odp, .ott).
All companies, people and figures are invented for practice."""
import csv
import hashlib
import io
import random
import re
import zipfile

from . import odf
from .checks import NAME_RULE
from .paths import lil_home
from .report import Report
from .odf import q

ROUTES = {"Freetown city": 28.0, "Freetown-Bo": 45.0, "Freetown-Makeni": 40.0, "Bo-Kenema": 34.0,
          "Makeni-Kabala": 37.0, "Freetown-Port Loko": 32.0}
NEW_RATES = {"Freetown city": 30.0, "Freetown-Bo": 47.5, "Freetown-Makeni": 42.0, "Bo-Kenema": 35.5,
             "Makeni-Kabala": 39.0, "Freetown-Port Loko": 33.5}
DRIVERS = ["Abu Conteh", "Isata Kamara", "Mohamed Sesay", "Fatu Turay", "Ibrahim Jalloh", "Mariama Bangura",
           "Sahr Kpakra", "Aminata Koroma"]
HEADER = ["date", "route", "driver", "parcels", "weight_kg", "fee_le", "status"]


def week(n):
    return lil_home() / "OFFICE" / f"W0{n}"


def _put(path, data, made):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data, encoding="utf-8", newline="\n")
        made.append(path.name)


def _csv(header, rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()


def _done(b, made):
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def _num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    if isinstance(v, str):
        s = v.replace(",", "").replace("Le", "").replace("%", "").strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def _close(a, b, tol=0.02):
    return a is not None and abs(a - b) <= max(tol, abs(b) * 0.0005)


def _norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def _open(r, path, kind, hint):
    """Open an OpenDocument file of the given kind (odt, ods, odp, ott) and report."""
    d = odf.open_doc(path) if path.is_file() else None
    ok = d is not None and d.mime == odf.MIME[kind]
    r.check(ok, f"{path.name} is a valid .{kind} file", hint)
    return d if ok else None


def _text_csv(r, path, hint):
    if not r.check(path.is_file(), f"{path.name} exists", hint):
        return []
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(io.StringIO(text))]


def _txt(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _words(s):
    return len(re.findall(r"[A-Za-z0-9'’-]+", s))


# ---------- data ----------
def deliveries(month=1, n=240):
    rng = random.Random(7000 + month)
    days = 31 if month == 1 else 28
    rows = []
    for i in range(n):
        route = rng.choice(list(ROUTES))
        weight = round(rng.uniform(0.5, 60), 1)
        status = rng.choices(["delivered", "late", "returned"], [78, 17, 5])[0]
        rows.append([f"2027-{month:02d}-{1 + i * days // n:02d}", route, rng.choice(DRIVERS), rng.randint(1, 12), weight,
                     round(weight * ROUTES[route], 2), status])
    return rows


def summary(rows):
    fees = sum(r[5] for r in rows)
    by_route = {}
    for r in rows:
        by_route.setdefault(r[1], [0, 0.0])
        by_route[r[1]][0] += 1
        by_route[r[1]][1] += r[5]
    return {"total fees": round(fees, 2), "total parcels": sum(r[3] for r in rows),
            "average weight": round(sum(r[4] for r in rows) / len(rows), 2),
            "delivered": sum(r[6] == "delivered" for r in rows), "late": sum(r[6] == "late" for r in rows),
            "by_route": {k: (v[0], round(v[1], 2)) for k, v in by_route.items()}}


def _find_label(rows, label):
    """Value in the first numeric cell to the right of a cell whose text is the label."""
    for row in rows:
        for i, v in enumerate(row):
            if isinstance(v, str) and _norm(v).rstrip(":") == label:
                for w in row[i + 1:]:
                    if _num(w) is not None:
                        return _num(w)
    return None


def _table(rows):
    """Header row (lower-case) and list of dict rows from a sheet's rows."""
    if not rows:
        return [], []
    head = [_norm(h) for h in rows[0]]
    return head, [dict(zip(head, r)) for r in rows[1:] if any(x not in (None, "") for x in r)]


def _sheet(r, d, name, hint):
    sh = odf.sheets(d) if d else {}
    got = next((v for k, v in sh.items() if _norm(k) == name.lower()), None)
    r.check(got is not None, f"Sheet '{name}' present", hint)
    return got or []


def _all_formulas(d):
    return [c.get(q("table:formula")) for c in d.content.iter(q("table:table-cell")) if c.get(q("table:formula"))]


# ---------- week 1: Writer ----------
MEMO = [("Title", "Fuel saving plan for 2027"), ("P", "To: All drivers and dispatchers. From: Mohamed Sesay, Operations Manager. Date: 4 January 2027."),
        ("H1", "Why we need to act"), ("P", "Fuel cost KFL Le 41,200 in December, 18% more than in June. Prices are not expected to fall this year."),
        ("H1", "What drivers will do"), ("L", "Switch off engines when waiting more than two minutes."),
        ("L", "Check tyre pressure every Monday morning."), ("L", "Plan routes with the dispatcher before leaving the depot."),
        ("H1", "What the office will do"), ("P", "Dispatch will group deliveries by area and share the plan by 7:30 each morning."),
        ("H1", "How we will measure it"), ("P", "We will compare fuel cost per parcel each month and report it at the monthly meeting.")]
POLICY_SECTIONS = ["Purpose", "Scope", "Before every trip", "On the road", "Accidents and incidents", "Fuel and payments",
                   "Rest and working hours", "Breaches of this policy"]
POLICY_TABLE = [["Check", "When", "Who"], ["Tyres and lights", "Before every trip", "Driver"],
                ["Brakes and fluids", "Every Monday", "Driver"], ["Full service", "Every 10,000 km", "Workshop"]]


def _raw_odt(paras):
    return odf.make_odt("".join(odf.p(t) for t in paras))


def seed_w01():
    made, b = [], week(1)
    _put(b / "memo-raw.odt", _raw_odt([t for _, t in MEMO]), made)
    body = ["Driver safety policy", "Version 1.0, January 2027"]
    for s in POLICY_SECTIONS:
        body += [s, f"This section explains {s.lower()} for every KFL driver. " * 3,
                 "Managers will check that drivers follow this section and record any problems in the incident log."]
    body.append("Vehicle checks (turn this text into a table): " + "; ".join(", ".join(r) for r in POLICY_TABLE))
    _put(b / "driver-policy-raw.odt", _raw_odt(body), made)
    _put(b / "letter-brief.md", LETTER_BRIEF, made)
    return _done(b, made)


LETTER_BRIEF = """# Letter brief

Write a formal letter from KFL to Mr Alhaji Bah, Procurement Manager, Sierra Rutile Supplies, 14 Wilkinson Road, Freetown.

- Reference: KFL/CS/2027/014
- Purpose: confirm the new delivery contract starts on 1 February 2027, deliveries every Tuesday and Friday, and the rate of Le 42.00 per kg on the Freetown-Makeni route.
- Ask him to confirm the delivery contact person and phone number by 25 January 2027.
- Sign as Mohamed Sesay, Operations Manager.
- KFL address: 22 Siaka Stevens Street, Freetown.
"""


def headings(d):
    out = []
    for h in d.content.iter(q("text:h")):
        out.append((int(h.get(q("text:outline-level"), "1")), _norm("".join(h.itertext()))))
    return out


def _para_styles(d):
    return [(p.get(q("text:style-name"), ""), _norm("".join(p.itertext()))) for p in d.content.iter(q("text:p"))]


def _a4(d):
    for pl in d.styles.iter(q("style:page-layout-properties")):
        w = pl.get(q("fo:page-width"), "")
        m = re.match(r"([\d.]+)(cm|mm|in)", w)
        if m:
            v = float(m.group(1)) * {"cm": 1, "mm": 0.1, "in": 2.54}[m.group(2)]
            if 20.8 <= v <= 21.2:
                return True
    return False


def of_w01_m1():
    r = Report("Office W1 M1: Styles, not formatting")
    d = _open(r, week(1) / "memo-styled.odt", "odt", "save the memo as OFFICE/W01/memo-styled.odt (File > Save As, ODF Text Document)")
    if not d:
        return r
    hs = headings(d)
    want = [_norm(t) for k, t in MEMO if k == "H1"]
    r.check(all((1, w) in hs for w in want) or all((2, w) in hs for w in want), "The four section titles use a Heading style",
            "click in each section title and choose Heading 1 (or Heading 2) from the styles list")
    title = _norm(MEMO[0][1])
    r.check(any(t == title and ("title" in s.lower()) for s, t in _para_styles(d)) or (1, title) in hs,
            "The memo title uses the Title (or Heading 1) style", "apply the Title style to the first line")
    items = [_norm("".join(li.itertext())) for li in d.content.iter(q("text:list-item"))]
    r.check(sum(any(_norm(t) in i for i in items) for k, t in MEMO if k == "L") == 3, "The three driver actions are a list",
            "select the three action lines and apply a bulleted list")
    r.check(len(hs) <= 8, "Body text is not styled as headings", "only titles should use Heading styles")
    return r


def of_w01_m2():
    r = Report("Office W1 M2: Page layout and long documents")
    d = _open(r, week(1) / "driver-policy.odt", "odt", "save as OFFICE/W01/driver-policy.odt")
    if not d:
        return r
    hs = [t for _, t in headings(d)]
    r.check(sum(_norm(s) in hs for s in POLICY_SECTIONS) == len(POLICY_SECTIONS), "All eight sections are headings", "apply Heading 1 to each section title")
    r.check(d.content.find(f".//{q('text:table-of-content')}") is not None, "Table of contents inserted", "Insert > Table of Contents and Index")
    r.check(_a4(d), "Page size is A4", "Format > Page Style > Page: A4")
    foot = d.styles.find(f".//{q('style:footer')}")
    r.check(foot is not None and foot.find(f".//{q('text:page-number')}") is not None, "Footer shows page numbers",
            "turn on the footer and Insert > Field > Page Number")
    tables = [t for t in d.content.iter(q("table:table"))]
    cells = [_norm("".join(c.itertext())) for t in tables for c in t.iter(q("table:table-cell"))]
    r.check(all(_norm(x) in cells for row in POLICY_TABLE for x in row), "Vehicle checks are a 3-column table",
            "Table > Convert > Text to Table, or insert a table and type the checks")
    r.check("turn this text into a table" not in _norm(d.text()), "The instruction line was removed", "delete the 'turn this text into a table' line")
    return r


def _is_pdf(p):
    return p.is_file() and p.read_bytes()[:5] == b"%PDF-"


def _is_docx(p):
    try:
        return "word/document.xml" in zipfile.ZipFile(p).namelist()
    except (zipfile.BadZipFile, FileNotFoundError):
        return False


def of_w01_m3():
    r = Report("Office W1 M3: A business letter, PDF and Word copy")
    d = _open(r, week(1) / "letter.odt", "odt", "save as OFFICE/W01/letter.odt")
    r.check(_is_pdf(week(1) / "letter.pdf"), "letter.pdf exported", "File > Export as PDF")
    r.check(_is_docx(week(1) / "letter.docx"), "letter.docx saved as a Word copy", "File > Save As, type Word 2007-365 (.docx)")
    if not d:
        return r
    t = " ".join(d.text().split())
    r.check("KFL/CS/2027/014" in t, "Reference included", "add the reference from the brief")
    r.check(re.search(r"(?i)dear mr\.? (alhaji )?bah", t), "Correct salutation", "Dear Mr Bah")
    r.check(re.search(r"(?i)yours sincerely", t), "Correct closing for a named reader", "use 'Yours sincerely' when you name the reader")
    r.check(all(x in t for x in ("1 February 2027", "25 January 2027")) and re.search(r"42(\.00)?\b", t), "Key facts included",
            "start date, reply date and the rate")
    n = _words(t)
    r.check(130 <= n <= 380, f"Length {n} words (130 to 380)", "keep the letter to one page")
    return r


# ---------- week 2: Calc formulas ----------
BUDGET = [("Fuel", 130000, 41200, 43150, 45520), ("Vehicle repairs", 60000, 15200, 24180, 19840),
          ("Salaries", 540000, 180000, 180000, 180000), ("Rent", 90000, 30000, 30000, 30000),
          ("Phones and data", 21000, 6430, 7120, 8890), ("Office supplies", 12000, 3150, 5280, 4710),
          ("Insurance", 45000, 15000, 15000, 15000), ("Training", 15000, 0, 6500, 9500)]


def seed_w02():
    made, b = [], week(2)
    _put(b / "deliveries-jan.csv", _csv(HEADER, deliveries(1)), made)
    _put(b / "rates-2027.csv", _csv(["route", "rate_per_kg"], list(NEW_RATES.items())), made)
    _put(b / "budget-q1.csv", _csv(["category", "budget", "jan", "feb", "mar"], BUDGET), made)
    return _done(b, made)


def of_w02_m1():
    r = Report("Office W2 M1: Data in, totals out")
    d = _open(r, week(2) / "deliveries.ods", "ods", "import deliveries-jan.csv and save as OFFICE/W02/deliveries.ods")
    if not d:
        return r
    data = _sheet(r, d, "Data", "rename the imported sheet to Data")
    r.check(len(data) == 241, f"Data sheet has all 240 rows plus header ({max(len(data) - 1, 0)})", "import every row; keep the header")
    s = _sheet(r, d, "Summary", "add a sheet named Summary")
    want = summary(deliveries(1))
    for k in ("total fees", "total parcels", "average weight", "delivered", "late"):
        r.check(_close(_find_label(s, k), want[k]), f"Summary: {k}", f"label a cell '{k.capitalize()}' and put its formula in the next cell")
    f = " ".join(odf.formula_cells(d, next((n for n in odf.sheets(d) if _norm(n) == "summary"), "")) or []).upper()
    r.check("SUM(" in f and "COUNTIF" in f and "AVERAGE(" in f, "Summary uses SUM, AVERAGE and COUNTIF formulas", "type formulas, not numbers")
    return r


def of_w02_m2():
    r = Report("Office W2 M2: Lookups and decisions")
    d = _open(r, week(2) / "deliveries.ods", "ods", "keep working in OFFICE/W02/deliveries.ods")
    if not d:
        return r
    head, rows = _table(_sheet(r, d, "Data", "the Data sheet"))
    r.check(all(h in head for h in ("new_rate", "new_fee", "band")), "Columns new_rate, new_fee and band added", "add the three column headers in row 1")
    data = deliveries(1)
    ok = sum(_close(_num(x.get("new_rate")), NEW_RATES[d0[1]]) and _close(_num(x.get("new_fee")), round(d0[4] * NEW_RATES[d0[1]], 2))
             and _norm(x.get("band")) == ("heavy" if d0[4] > 30 else "standard") for x, d0 in zip(rows, data))
    r.check(ok >= 238, f"Rows correct: {ok}/240", "new_rate by lookup from the Rates sheet; new_fee = weight_kg * new_rate; band = heavy if over 30 kg")
    f = " ".join(_all_formulas(d)).upper()
    r.check(re.search(r"VLOOKUP|XLOOKUP|INDEX\(", f) and "IF(" in f, "Uses a lookup formula and IF", "use VLOOKUP (or XLOOKUP) and IF")
    return r


def of_w02_m3():
    r = Report("Office W2 M3: A budget that checks itself")
    d = _open(r, week(2) / "budget.ods", "ods", "save as OFFICE/W02/budget.ods")
    if not d:
        return r
    head, rows = _table(_sheet(r, d, "Budget", "name the sheet Budget"))
    grand = sum(sum(x[2:]) for x in BUDGET)
    ok = 0
    for b in BUDGET:
        x = next((y for y in rows if _norm(y.get("category")) == _norm(b[0])), {})
        tot = sum(b[2:])
        share = _num(x.get("share"))
        share = share / 100 if share and share > 1 else share
        ok += _close(_num(x.get("total")), tot) and _close(_num(x.get("variance")), b[1] - tot) and _close(share, tot / grand, 0.001)
    r.check(ok == len(BUDGET), f"total, variance and share correct for {ok}/{len(BUDGET)} categories",
            "total = jan+feb+mar; variance = budget - total; share = total / grand total")
    f = _all_formulas(d)
    r.check(any(re.search(r"\$[A-Z]{1,3}\$?\d", x) for x in f), "An absolute reference ($) is used", "share needs the grand total cell fixed, e.g. $F$10")
    r.check(d.content.find(f".//{q('calcext:conditional-formats')}") is not None or d.content.find(f".//{q('style:map')}") is not None,
            "Conditional formatting highlights overspending", "Format > Conditional > Condition: variance less than 0")
    return r


# ---------- week 3: analysis and charts ----------
CHARTS = [("C1", "Column chart of monthly fees where the vertical axis starts at Le 190,000, so a 3% rise looks like a doubling.", "truncated_axis"),
          ("C2", "Pie chart with 14 slices, one per driver, most under 5%.", "too_many_slices"),
          ("C3", "3D pie chart where the front slice looks larger than a bigger slice at the back.", "3d_distortion"),
          ("C4", "Line chart with no axis titles, no units and no chart title.", "no_labels"),
          ("C5", "Line chart joining six routes as if they were points in time.", "wrong_chart_type"),
          ("C6", "Fuel cost and parcels on two different vertical axes, scaled so the lines cross exactly in March.", "dual_axis"),
          ("C7", "Chart of late deliveries showing only the best two weeks of the quarter.", "cherry_picked"),
          ("C8", "Clearly titled column chart of parcels by route, axis from zero, sorted largest to smallest.", "fine")]


def seed_w03():
    made, b = [], week(3)
    _put(b / "deliveries-jan.csv", _csv(HEADER, deliveries(1)), made)
    _put(b / "charts-to-critique.csv", _csv(["id", "description"], [(i, t) for i, t, _ in CHARTS]), made)
    return _done(b, made)


def of_w03_m1():
    r = Report("Office W3 M1: Sort, filter and pivot")
    d = _open(r, week(3) / "analysis.ods", "ods", "save as OFFICE/W03/analysis.ods")
    if not d:
        return r
    r.check(d.content.find(f".//{q('table:data-pilot-table')}") is not None, "A pivot table is present", "Insert > Pivot Table on the Data sheet")
    flat = [v for rows in odf.sheets(d).values() for row in rows for v in row]
    want = summary(deliveries(1))["by_route"]
    found = sum(any(_close(_num(v), fee) for v in flat) and any(_num(v) == n for v in flat) for n, fee in want.values())
    r.check(found == len(want), f"Pivot shows count and total fee for each route ({found}/{len(want)})", "rows: route; data: count of route and sum of fee_le")
    r.check(d.content.find(f".//{q('table:database-range')}") is not None, "AutoFilter added to the data", "Data > AutoFilter")
    return r


def of_w03_m2():
    r = Report("Office W3 M2: Charts that answer a question")
    d = _open(r, week(3) / "analysis.ods", "ods", "keep working in OFFICE/W03/analysis.ods")
    if not d:
        return r
    ch = odf.charts(d)
    kinds = {k for k, _ in ch}
    r.check("bar" in kinds, "Column or bar chart of fees by route", "Insert > Chart > Column from the pivot")
    r.check("line" in kinds, "Line chart of parcels by day", "make a daily total first, then a Line chart")
    r.check(len(ch) >= 2 and all(t for _, t in ch), "Every chart has a title", "Chart > Titles")
    return r


def of_w03_m3():
    r = Report("Office W3 M3: Honest charts and clear findings")
    rows = _text_csv(r, week(3) / "chart-critique.csv", "write OFFICE/W03/chart-critique.csv (id,problem)")
    got = {x.get("id", "").upper(): _norm(x.get("problem")) for x in rows}
    right = sum(got.get(i) == p for i, _, p in CHARTS)
    r.check(right >= 7, f"Chart problems named correctly: {right}/8 (need 7)",
            "problems: truncated_axis, too_many_slices, 3d_distortion, no_labels, wrong_chart_type, dual_axis, cherry_picked, fine")
    t = _txt(week(3) / "findings.md")
    r.check(t, "findings.md exists", "write OFFICE/W03/findings.md")
    s = summary(deliveries(1))
    busiest = max(s["by_route"], key=lambda k: s["by_route"][k][1])
    digits = re.sub(r"[,\s]", "", t)
    r.check(busiest.lower() in t.lower(), "Names the route with the highest fees", "which route earned most?")
    r.check(str(int(s["total fees"])) in digits, "States January's total fees", "give the total from your Summary")
    r.check(len(re.findall(r"(?m)^\s*(?:[-*]|\d+\.)\s+\S", t)) >= 3, "At least three findings as a list", "one finding per line")
    return r


# ---------- week 4: Impress ----------
def slides(d):
    """List of (title, body words, notes text, frames) per slide."""
    out = []
    pres = d.content.find(f".//{q('office:presentation')}")
    for pg in (pres if pres is not None else []):
        if pg.tag != q("draw:page"):
            continue
        title, words, notes = "", 0, ""
        for fr in pg:
            if fr.tag == q("presentation:notes"):
                notes = " ".join("".join(p.itertext()) for p in fr.iter(q("text:p")))
                continue
            txt = " ".join("".join(p.itertext()) for p in fr.iter(q("text:p")))
            if fr.get(q("presentation:class")) == "title":
                title = txt.strip()
            else:
                words += _words(txt)
        out.append((title, words, notes.strip(), pg))
    return out


def seed_w04():
    made, b = [], week(4)
    _put(b / "briefing-brief.md", """# Briefing brief

Prepare a 5 to 7 minute briefing for KFL's managers: "January deliveries and what to do next".
Use your W02 and W03 results. Audience: busy managers who decide budgets. They want: what happened,
why it matters, what you recommend, what it costs, and the decision you need from them.
""", made)
    return _done(b, made)


def of_w04_m1():
    r = Report("Office W4 M1: Slides with a story")
    d = _open(r, week(4) / "briefing.odp", "odp", "save as OFFICE/W04/briefing.odp")
    if not d:
        return r
    s = slides(d)
    r.check(6 <= len(s) <= 10, f"{len(s)} slides (6 to 10)", "one idea per slide")
    r.check(s and all(t for t, *_ in s), "Every slide has a title", "use layouts with a title box")
    r.check(all(w <= 40 for _, w, _, _ in s), "No slide has more than 40 words", "move detail into the speaker notes")
    r.check(sum(_words(n) >= 15 for _, _, n, _ in s) >= 4, "Speaker notes on at least 4 slides", "View > Notes")
    r.check(any(re.search(r"(?i)decision|decide|approve|recommend", t) for t, *_ in s), "A slide asks for a decision or recommends",
            "end with the decision you need")
    return r


def of_w04_m2():
    r = Report("Office W4 M2: Visuals on slides")
    d = _open(r, week(4) / "briefing.odp", "odp", "keep working in OFFICE/W04/briefing.odp")
    if not d:
        return r
    frames = list(d.content.iter(q("draw:frame")))
    imgs = [f for f in frames if f.find(q("draw:image")) is not None and f.find(q("draw:object")) is None]
    r.check(any(((f.find(q("svg:title")) is not None and "".join(f.find(q("svg:title")).itertext()).strip())
                 or (f.find(q("svg:desc")) is not None and "".join(f.find(q("svg:desc")).itertext()).strip())) for f in imgs),
            "An image with alternative text", "right-click the image > Description: add a title or description")
    r.check(odf.charts(d) or any(f.find(q("table:table")) is not None for f in frames), "A chart or table from your analysis",
            "paste your chart or insert a table")
    r.check(all(w <= 40 for _, w, _, _ in slides(d)), "Still no slide over 40 words", "keep slides short")
    return r


def of_w04_m3():
    r = Report("Office W4 M3: Rehearse and deliver")
    r.check(_is_pdf(week(4) / "briefing-handout.pdf"), "briefing-handout.pdf exported", "File > Export as PDF")
    d = odf.open_doc(week(4) / "briefing.odp") if (week(4) / "briefing.odp").is_file() else None
    n = len(slides(d)) if d else 0
    rows = _text_csv(r, week(4) / "rehearsal.csv", "write OFFICE/W04/rehearsal.csv (slide,seconds)")
    secs = [_num(x.get("seconds")) or 0 for x in rows]
    r.check(n and len(rows) == n, f"A timing for every slide ({len(rows)} of {n})", "time each slide in a full rehearsal")
    r.check(300 <= sum(secs) <= 420, f"Total {int(sum(secs))} seconds (5 to 7 minutes)", "cut or slow down")
    t = _txt(week(4) / "rehearsal-notes.md")
    r.check(_words(t) >= 60, "Rehearsal notes written (60+ words)", "what you changed after rehearsing, and likely questions")
    return r


# ---------- week 5: collaboration ----------
CHANGES = [("c1", "insertion", "Deliveries are made every Tuesday and Friday.", "accept"),
           ("c2", "deletion", "KFL accepts no responsibility for any loss.", "accept"),
           ("c3", "insertion", "The customer may cancel without notice at any time.", "reject"),
           ("c4", "insertion", "Payment is due within 30 days of the invoice date.", "accept"),
           ("c5", "deletion", "Disputes will be settled under the laws of Sierra Leone.", "reject")]


def _contract():
    regions, body = [], [odf.p("Delivery agreement between KFL and Sierra Rutile Supplies (draft for review)"),
                         odf.p("This agreement starts on 1 February 2027.")]
    for cid, kind, text, _ in CHANGES:
        info = f"<office:change-info><dc:creator>Alhaji Bah</dc:creator><dc:date>2027-01-20T10:00:00</dc:date></office:change-info>"
        if kind == "insertion":
            regions.append(f'<text:changed-region text:id="{cid}"><text:insertion>{info}</text:insertion></text:changed-region>')
            body.append(f'<text:p text:style-name="Standard"><text:change-start text:change-id="{cid}"/>{text}<text:change-end text:change-id="{cid}"/></text:p>')
        else:
            regions.append(f'<text:changed-region text:id="{cid}"><text:deletion>{info}<text:p>{text}</text:p></text:deletion></text:changed-region>')
            body.append(f'<text:p text:style-name="Standard"><text:change text:change-id="{cid}"/></text:p>')
    body.append(odf.p("Rates are set out in Schedule 1 and may change once a year with 30 days' written notice."))
    note = ('<text:p text:style-name="Standard"><office:annotation><dc:creator>Alhaji Bah</dc:creator><dc:date>2027-01-20T10:05:00</dc:date>'
            '<text:p>Can we agree a named contact for each delivery day?</text:p></office:annotation>Contacts are listed in Schedule 2.</text:p>')
    tracked = '<text:tracked-changes text:track-changes="true">' + "".join(regions) + "</text:tracked-changes>"
    return odf.make_odt("".join(body) + note, tracked=tracked)


REVIEW_BRIEF = """# Review brief

Alhaji Bah sent the agreement back with tracked changes and one comment.
Mohamed Sesay's decisions:

- Accept: the delivery days, removing "no responsibility for any loss", and the 30-day payment term.
- Reject: cancelling without notice (we need 30 days), and removing the Sierra Leone law clause.
- Reply to the comment: yes, Fatu Turay (Tuesday) and Ibrahim Jalloh (Friday).
"""


def seed_w05():
    made, b = [], week(5)
    _put(b / "agreement-from-customer.odt", _contract(), made)
    _put(b / "review-brief.md", REVIEW_BRIEF, made)
    drive = b / "shared-drive"
    for name, ver, status, date in VERSIONS:
        _put(drive / name, _version_doc(ver, status, date), made)
    return _done(b, made)


VERSIONS = [("ops report.odt", "1.0", "Draft", "2027-02-02"), ("ops report FINAL.odt", "1.1", "Draft", "2027-02-09"),
            ("ops report final (2).odt", "1.2", "Approved", "2027-02-14"), ("Copy of ops report.odt", "1.1", "Draft", "2027-02-09"),
            ("ops report FINAL really.odt", "1.3", "Draft", "2027-02-16"), ("ops-report-old.odt", "0.9", "Draft", "2027-01-28")]


def _version_doc(ver, status, date):
    return _raw_odt(["Monthly operations report, January 2027", f"Version {ver}. Status: {status}. Date: {date}.",
                     "Deliveries rose in January; late deliveries are the main concern.",
                     "Approved by Mohamed Sesay." if status == "Approved" else "Not yet approved."])


def of_w05_m1():
    r = Report("Office W5 M1: Track changes and comments")
    d = _open(r, week(5) / "agreement-reviewed.odt", "odt", "save as OFFICE/W05/agreement-reviewed.odt")
    if not d:
        return r
    r.check(d.content.find(f".//{q('text:changed-region')}") is None, "No tracked changes left open", "Edit > Track Changes > Manage: accept or reject each")
    t = _norm(d.text())
    ok = sum((_norm(text) in t) == ((kind == "insertion") == (dec == "accept")) for _, kind, text, dec in CHANGES)
    r.check(ok == len(CHANGES), f"Each change handled as the brief says ({ok}/{len(CHANGES)})", "follow the review brief for each change")
    notes = [" ".join("".join(p.itertext()) for p in a.iter(q("text:p"))) for a in d.content.iter(q("office:annotation"))]
    r.check(any(re.search(r"(?i)fatu", n) and re.search(r"(?i)ibrahim", n) for n in notes), "Comment answered with both contacts",
            "reply to the comment (right-click > Reply)")
    return r


def of_w05_m2():
    r = Report("Office W5 M2: A company template")
    d = _open(r, week(5) / "kfl-letter.ott", "ott", "File > Templates > Save as Template, or Save As type ODF Text Document Template (.ott) to OFFICE/W05/kfl-letter.ott")
    if not d:
        return r
    names = [(s.get(q("style:display-name")) or s.get(q("style:name")) or "") for s in d.styles.iter(q("style:style"))]
    kfl = [n for n in names if n.replace("_20_", " ").lower().startswith("kfl")]
    r.check(len(kfl) >= 2, f"At least two KFL paragraph styles ({len(kfl)})", "create styles named e.g. 'KFL Address' and 'KFL Body'")
    used = {p.get(q("text:style-name"), "") for p in d.content.iter(q("text:p"))} | {
        s.get(q("style:parent-style-name"), "") for s in d.content.iter(q("style:style"))}
    r.check(any(u.replace("_20_", " ").lower().startswith("kfl") for u in used), "A KFL style is used in the template", "apply your styles")
    r.check(d.content.find(f".//{q('text:date')}") is not None, "Date field inserted", "Insert > Field > Date")
    head = d.styles.find(f".//{q('style:header')}")
    foot = d.styles.find(f".//{q('style:footer')}")
    hf = " ".join("".join(x.itertext()) for x in (head, foot) if x is not None)
    r.check("22 Siaka Stevens Street" in hf, "Company address in header or footer", "put KFL's address in the header or footer")
    return r


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""


def of_w05_m3():
    r = Report("Office W5 M3: Versions and file names")
    b = week(5)
    clean = sorted((b / "clean").glob("*")) if (b / "clean").is_dir() else []
    r.check(len(clean) == 1, f"Exactly one file in clean/ ({len(clean)})", "put only the approved current version in OFFICE/W05/clean/")
    if clean:
        want = _version_doc("1.2", "Approved", "2027-02-14")
        r.check(clean[0].read_bytes() == want, "The approved version 1.2 was chosen", "open each file: look for Status: Approved")
        r.check(NAME_RULE.match(clean[0].name) and clean[0].name.startswith("2027-02-14") and "v1-2" in clean[0].name,
                f"Name follows the rule: {clean[0].name}", "e.g. 2027-02-14_ops-report_v1-2.odt")
    arch = sorted((b / "archive").glob("*")) if (b / "archive").is_dir() else []
    r.check(len(arch) == 4, f"Four older or draft versions archived ({len(arch)})", "move the others to archive/; delete the exact duplicate")
    r.check(arch and all(NAME_RULE.match(a.name) for a in arch), "Archived names follow the rule", "date_topic_version.odt")
    rows = _text_csv(r, b / "versions.csv", "write OFFICE/W05/versions.csv (old_name,new_name,action)")
    r.check(len(rows) == len(VERSIONS), f"Every original file accounted for ({len(rows)}/{len(VERSIONS)})", "one row per original file")
    r.check(any(_norm(x.get("action")) == "deleted duplicate" for x in rows), "The duplicate copy is recorded as deleted", "action: deleted duplicate")
    return r


# ---------- week 6: automation and project ----------
CUSTOMERS = [("Aminata Koroma", "76 123 456", "Western Area Urban"), ("Abdul Rahman Kanu", "78 220 931", "Bo"),
             ("Fatmata Sesay", "30 551 204", "Kenema"), ("John Williams", "76 908 112", "Western Area Urban"),
             ("Hawa Mansaray", "77 431 090", "Bombali"), ("Sorie Fofanah", "88 640 213", "Port Loko"),
             ("Kadiatu Bangura", "79 115 772", "Western Area Rural"), ("Musa Kamara", "76 350 618", "Tonkolili"),
             ("Christiana Cole", "99 207 344", "Western Area Urban"), ("Alusine Bah", "75 812 006", "Kambia"),
             ("Mariatu Jalloh", "33 474 591", "Bo"), ("Emmanuel Lahai", "76 019 883", "Kailahun")]
OVERDUE = [12500, 0, 4850, 31000, 0, 7225, 1500, 0, 19840, 5600, 0, 8990]


def _messy(i, name, phone):
    n = name if i % 3 else "  " + name.upper().replace(" ", "  ") + " "
    n = n.lower() if i % 4 == 1 else n
    a, b, c = phone.split()
    fmt = [f"+232 {a} {b} {c}", f"0{a}{b}{c}", f"232-{a}-{b}{c}", f"(0{a}) {b}-{c}"][i % 4]
    return n, fmt


def customers_raw():
    rows = []
    for i, ((name, phone, dist), owed) in enumerate(zip(CUSTOMERS, OVERDUE)):
        n, ph = _messy(i, name, phone)
        rows.append([n, ph, dist, owed])
    for i in (1, 5, 8):
        n, ph = _messy(i + 1, *CUSTOMERS[i][:2])
        rows.append([n, ph, CUSTOMERS[i][2], OVERDUE[i]])
    return rows


def seed_w06():
    made, b = [], week(6)
    _put(b / "customers-raw.csv", _csv(["name", "phone", "district", "overdue_le"], customers_raw()), made)
    _put(b / "deliveries-feb.csv", _csv(HEADER, deliveries(2, 260)), made)
    return _done(b, made)


def of_w06_m1():
    r = Report("Office W6 M1: Clean data with formulas")
    d = _open(r, week(6) / "customers.ods", "ods", "save as OFFICE/W06/customers.ods")
    if not d:
        return r
    head, rows = _table(_sheet(r, d, "Clean", "add a sheet named Clean with the cleaned list"))
    r.check(len(rows) == len(CUSTOMERS), f"{len(rows)} customers after removing duplicates (want {len(CUSTOMERS)})", "Data > More Filters > Standard Filter > No duplications")
    good_names = sum(n in {str(x.get("name") or "") for x in rows} for n, _, _ in CUSTOMERS)
    r.check(good_names == len(CUSTOMERS), f"Names trimmed and in proper case ({good_names}/{len(CUSTOMERS)})", "=PROPER(TRIM(A2))")
    phones = {str(x.get("phone") or "").strip() for x in rows}
    good = sum(f"+232 {p}" in phones for _, p, _ in CUSTOMERS)
    r.check(good == len(CUSTOMERS), f"Phones in the form +232 76 123 456 ({good}/{len(CUSTOMERS)})", "use SUBSTITUTE or REGEX to rebuild the number")
    f = " ".join(_all_formulas(d)).upper()
    r.check(re.search(r"TRIM|PROPER", f) and re.search(r"SUBSTITUTE|REGEX|MID\(|RIGHT\(", f), "Cleaned with formulas", "use TRIM, PROPER and SUBSTITUTE or REGEX")
    return r


def of_w06_m2():
    r = Report("Office W6 M2: Mail merge")
    tpl = _open(r, week(6) / "reminder-template.odt", "odt", "save the letter with fields as OFFICE/W06/reminder-template.odt")
    if tpl:
        r.check(tpl.content.find(f".//{q('text:database-display')}") is not None, "Template uses mail merge fields", "Insert > Field > More Fields > Database")
    d = _open(r, week(6) / "reminders.odt", "odt", "Tools > Mail Merge Wizard: save merged document as a single file OFFICE/W06/reminders.odt")
    if not d:
        return r
    t = " ".join(d.text().split())
    owing = [(n, o) for (n, _, _), o in zip(CUSTOMERS, OVERDUE) if o > 0]
    r.check(all(n in t for n, _ in owing), f"A letter for each of the {len(owing)} customers who owe money", "filter the data: overdue_le greater than 0")
    r.check(not any(n in t for (n, _, _), o in zip(CUSTOMERS, OVERDUE) if o == 0), "No letters to customers who owe nothing", "exclude 0 balances")
    amounts = re.sub(r"[,\s]", "", t)
    r.check(all(str(o) in amounts or f"{o:.2f}" in amounts for _, o in owing), "Each letter shows the amount owed", "merge the overdue_le field")
    return r


def of_w06_m3():
    r = Report("Office W6 M3: Monthly operations report (course project)")
    b, want = week(6), summary(deliveries(2, 260))
    d = _open(r, b / "ops-report.ods", "ods", "save the workbook as OFFICE/W06/ops-report.ods")
    if d:
        s = _sheet(r, d, "Summary", "a Summary sheet")
        for k in ("total fees", "total parcels", "delivered", "late"):
            r.check(_close(_find_label(s, k), want[k]), f"February {k} correct", "use formulas over the February data")
        r.check(len(odf.charts(d)) >= 2 and all(t for _, t in odf.charts(d)), "Two or more titled charts", "Insert > Chart")
    m = _open(r, b / "ops-report.odt", "odt", "save the memo as OFFICE/W06/ops-report.odt")
    if m:
        r.check(len(headings(m)) >= 4, "Memo has 4+ headings", "use Heading styles")
        r.check(m.content.find(f".//{q('table:table')}") is not None, "Memo includes a table", "insert a small summary table")
        foot = m.styles.find(f".//{q('style:footer')}")
        r.check(foot is not None and foot.find(f".//{q('text:page-number')}") is not None, "Page numbers in the footer", "Insert > Field > Page Number")
        r.check(str(int(want["total fees"])) in re.sub(r"[,\s]", "", m.text()), "Memo states February's total fees", "quote the figure from your Summary")
    p = _open(r, b / "ops-briefing.odp", "odp", "save the slides as OFFICE/W06/ops-briefing.odp")
    if p:
        s = slides(p)
        r.check(5 <= len(s) <= 8 and all(w <= 40 for _, w, _, _ in s), f"{len(s)} slides (5 to 8), none over 40 words", "short slides, detail in notes")
    r.check(_is_pdf(b / "ops-report.pdf"), "ops-report.pdf exported", "export the memo as PDF")
    return r


SEEDS = {f"of-w0{i}": f for i, f in enumerate([seed_w01, seed_w02, seed_w03, seed_w04, seed_w05, seed_w06], 1)}
CHECKS = {f"of-w0{w}-m{m}": globals()[f"of_w0{w}_m{m}"] for w in range(1, 7) for m in range(1, 4)}
