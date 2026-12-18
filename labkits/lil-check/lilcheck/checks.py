"""Lab checks. Each returns a Report. Checks read files only; they never upload anything."""
import csv
import io
import re
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses

from . import doctor
from .paths import lil_home, load
from .secrets import scan_files
from .report import Report
from .seeds import deliveries_rows

NAME_RULE = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_[a-z0-9-]+\.[a-z0-9]+$")
FUEL_PER_KM = 32


def _csv_rows(path):
    """Read a CSV saved by any spreadsheet app: UTF-8 (with or without BOM), else Windows-1252."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    return list(csv.DictReader(io.StringIO(text)))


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
    rows = list(_csv_rows(path))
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
    rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in _csv_rows(path)]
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
    got = {row["id"].strip(): row for row in _csv_rows(path) if row.get("id")}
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


def _read_mail(path):
    """Parse an .eml, or a .txt that starts with To/Cc/Subject/Attachments header lines."""
    msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    addrs = lambda h: {a.lower() for _, a in getaddresses([str(msg.get(h, ""))]) if a}
    attach = [a.get_filename() for a in msg.iter_attachments()] if msg.is_multipart() else []
    if not attach and msg.get("Attachments"):
        attach = [x.strip() for x in str(msg["Attachments"]).split(",") if x.strip()]
    body = msg.get_body(preferencelist=("plain",)) if msg.is_multipart() else msg
    text = body.get_content() if body else ""
    return {"to": addrs("To"), "cc": addrs("Cc"), "subject": str(msg.get("Subject", "")), "attachments": attach, "body": text}


def _mail(outbox, prefix):
    hits = sorted(p for p in outbox.glob(f"{prefix}*") if p.suffix.lower() in (".eml", ".txt")) if outbox.exists() else []
    return _read_mail(hits[0]) if hits else None


def w04_m1() -> Report:
    r = Report("Week 4, Mission 1: Email that gets answered")
    spec = load("w04-email-lab.json")
    lab = lil_home() / "W04" / "email-lab"
    if not r.check(lab.exists(), "Email lab exists", "run: lil-check seed w04"):
        return r
    koroma = next(p["email"] for p in spec["people"] if "Koroma" in p["name"]).lower()
    mariama = next(p["email"] for p in spec["people"] if "Kamara" in p["name"]).lower()
    m = _mail(lab / "outbox", "1")
    if r.check(m is not None, "Payment email saved as outbox/1-...eml or .txt", "save it in outbox with a name starting with 1"):
        r.check(koroma in m["to"], "Mr Koroma is in To", f"put {koroma} in To")
        r.check(mariama in m["cc"], "Mariama is copied (Cc)", f"put {mariama} in Cc")
        nums = [i["number"] for i in spec["invoices"]]
        r.check(all(n in m["subject"] for n in nums), "Subject names all three invoices", "e.g. Payment due: invoices " + ", ".join(nums))
        names = [i["file"] for i in spec["invoices"]]
        r.check(sorted(m["attachments"]) == sorted(names), f"The three invoices are attached ({len(m['attachments'])} found)", "attach exactly the three invoice PDFs")
        r.check(re.search(r"(?i)\b(by|before)\b[^.\n]*\d", m["body"]), "Body asks for action by a date", "add a request with a deadline")
    m2 = _mail(lab / "outbox", "2")
    if r.check(m2 is not None, "Statement reply saved as outbox/2-...", "save it in outbox with a name starting with 2"):
        r.check(m2["to"] == {koroma} and not m2["cc"], "Reply goes to Mr Koroma only", "use Reply, not Reply all; no Cc")
        r.check(spec["statement"] in m2["attachments"], "Statement attached", f"attach {spec['statement']}")
    notes = lab / "fraud-notes.txt"
    text = notes.read_text(encoding="utf-8", errors="replace").lower() if notes.is_file() else ""
    r.check(re.search(r"cernent|look-?alike|domain|address|spell", text) and re.search(r"call|phone|verify|known number", text),
            "Fraud email: suspicious sender spotted and verification by phone stated",
            "look closely at the sender's address; say how you would verify (call a known number)")
    return r


def w04_m2() -> Report:
    r = Report("Week 4, Mission 2: Messages and channels")
    path = lil_home() / "W04" / "channel-audit.csv"
    if not r.check(path.is_file(), "Channel audit exists", "run: lil-check seed w04"):
        return r
    key = {str(m["id"]): m for m in load("w04-messages.json")["messages"]}
    got = {row["id"].strip(): row for row in _csv_rows(path) if row.get("id")}
    norm = lambda v: re.sub(r"[^a-z]", "", (v or "").lower())
    right = sum(1 for k, m in key.items() if norm(got.get(k, {}).get("channel")) == norm(m["key"]))
    r.check(right >= 32, f"Channels correct: {right}/40 (need 32)", "think: urgent and needs talking = call; outside people or records = email")
    personal = {k for k, m in key.items() if m.get("personal")}
    flagged = {k for k, row in got.items() if norm(row.get("personal_data")) in ("yes", "y", "true")}
    r.check(personal <= flagged, f"All {len(personal)} personal-data or secret messages flagged", "look again for numbers, IDs, PINs and payslips")
    r.check(len(flagged - personal) <= 1, "No ordinary messages wrongly flagged as personal data", "only flag messages that identify a person or reveal a secret")
    reasons = [k for k in personal if len((got.get(k, {}).get("reason") or "").split()) < 3]
    r.check(not reasons, "Each personal-data message has a reason and an action", "write what should happen and why")
    return r


def w04_m3() -> Report:
    r = Report("Week 4, Mission 3: Run an online meeting")
    w04 = lil_home() / "W04"
    inv = next((p for p in sorted(w04.glob("invitation.*")) if p.suffix.lower() in (".txt", ".ics", ".md")), None) if w04.exists() else None
    if r.check(inv is not None, "Invitation saved as W04/invitation.txt or .ics", "save a copy of the invitation text"):
        t = inv.read_text(encoding="utf-8", errors="replace")
        r.check(re.search(r"https?://", t), "Invitation has the meeting link", "add the Jitsi link")
        r.check(re.search(r"(?i)\b(GMT|UTC|WAT|time ?zone|TZID)\b", t), "Invitation states the time zone", "write the time zone, e.g. 09:00 GMT")
        r.check(re.search(r"(?i)agenda", t), "Invitation has an agenda", "list 3 to 5 agenda items")
    mins = w04 / "minutes.md"
    if not r.check(mins.is_file(), "Minutes saved as W04/minutes.md", "start from minutes-template.md"):
        return r
    t = mins.read_text(encoding="utf-8", errors="replace")
    r.check(re.search(r"(?im)^Attendees:\s*\S", t), "Attendees listed", "fill the Attendees line")
    dec = t.split("## Decisions", 1)[-1].split("##", 1)[0]
    r.check(re.search(r"(?m)^\s*\d+\.\s*\S", dec), "At least one decision recorded", "write each decision as a numbered line")
    act = t.split("## Actions", 1)[-1].split("##", 1)[0]
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in act.splitlines() if l.strip().startswith("|")]
    rows = [x for x in rows[2:] if len(x) >= 3 and all(x[:3])]
    r.check(rows, f"Actions with what, who and by when ({len(rows)})", "fill every column for each action")
    return r


CHECKS = {"w01-m1": w01_m1, "w04-m1": w04_m1, "w04-m2": w04_m2, "w04-m3": w04_m3, "w01-m2": w01_m2, "w02-m1": w02_m1, "w03-m1": w03_m1, "w03-m2": w03_m2,
          "w05-m3": w05_m3, "w06-m2": w06_m2, "w06-final": w06_final}


# ---------------- added checks: W02 M2/M3, W03 M3, W05 M1/M2, W06 M1 ----------------
import hashlib as _hashlib
import zipfile as _zipfile


def _txt(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def _first(base, pattern):
    hits = sorted(base.glob(pattern)) if base.exists() else []
    return hits[0] if hits else None


def w02_m2() -> Report:
    from .seeds import _make
    r = Report("Week 2, Mission 2: Find anything")
    base = lil_home() / "W02"
    ans = _txt(base / "find-answers.md")
    r.check(ans, "find-answers.md exists", "write your three answers in W02/find-answers.md")
    _has_line = lambda pat: any(re.search(pat, l, re.I) for l in ans.splitlines())
    r.check(_has_line(r"sierra.*\b2\b|\b2\b.*sierra"), "Sierra Cement invoices: 2", "search the KFL folder for 'sierra cement'")
    r.check(_has_line(r"(photo|jan).*\b6\b|\b6\b.*(photo|jan)"), "January photos: 6", "search by date taken or by date in the name")
    r.check(_has_line(r"2027-02-01|fuel"), "Most recent price list: fuel prices, 2027-02-01", "sort price lists by date")
    spec = load("w02-downloads-mess.json")["files"]
    want = {}
    for ref, e in enumerate(spec, 1):
        if e["name"] in ("invoice sierra cement jan.pdf", "inv 0101 sierra cement.pdf", "fuel prices feb.xlsx"):
            want[_hashlib.sha256(_make(e["name"], e, ref)).hexdigest()] = e["name"]
    zips = [p for p in base.rglob("*.zip") if NAME_RULE.match(p.name)] if base.exists() else []
    if r.check(zips, "A ZIP named by the rule (YYYY-MM-DD_what_who.zip)", "create the ZIP in W02 and name it with the rule"):
        with _zipfile.ZipFile(zips[0]) as z:
            members = [z.read(i) for i in z.infolist() if not i.is_dir()]
        got = {_hashlib.sha256(m).hexdigest() for m in members}
        r.check(len(members) == 3 and got == set(want), f"ZIP holds exactly the 3 files ({len(members)} found)", "two Sierra Cement invoices and the latest price list only")
    zt = base / "zip-test"
    files = [p for p in zt.rglob("*") if p.is_file()] if zt.exists() else []
    r.check({_hashlib.sha256(p.read_bytes()).hexdigest() for p in files} == set(want) and len(files) == 3, "W02/zip-test holds the 3 extracted files", "extract the ZIP into W02/zip-test")
    return r


def w02_m3() -> Report:
    r = Report("Week 2, Mission 3: Never lose it")
    base = lil_home() / "W02"
    plan = _txt(base / "backup-plan.md")
    r.check(plan and re.search(r"\b3\b", plan) and re.search(r"\b2\b", plan) and re.search(r"off-?site|cloud|another (place|building)", plan, re.I)
            and re.search(r"daily|weekly|every|monthly", plan, re.I), "3-2-1 plan: copies, media, off-site, frequency", "write W02/backup-plan.md")
    kfl = base / "KFL"
    n = len([p for p in kfl.rglob("*") if p.is_file()]) if kfl.exists() else 0
    backups = [p for p in base.rglob("backup_*") if p.is_dir() and re.match(r"backup_\d{4}-\d{2}-\d{2}$", p.name)] if base.exists() else []
    ok = any(len([q for q in b.rglob("*") if q.is_file()]) >= n > 0 for b in backups)
    r.check(ok, f"backup_YYYY-MM-DD folder with all {n} KFL files", "copy W02/KFL to pretend-usb/backup_YYYY-MM-DD (or your USB and say so in the log)")
    log = _txt(base / "backup-log.csv") or _txt(base / "backup-log.md")
    r.check(log and re.search(r"\d{4}-\d{2}-\d{2}", log) and re.search(r"\byes\b", log, re.I), "Backup log has a dated entry with restore tested = yes",
            "W02/backup-log.csv: date, what, where, restore tested")
    r.info("Your tutor checks the sharing screenshot.")
    return r


def w03_m3() -> Report:
    r = Report("Week 3, Mission 3: Use it honestly")
    base = lil_home() / "W03"
    cred = _txt(base / "image-credits.md")
    r.check(re.search(r"CC0|CC BY(?!-)", cred) and re.search(r"CC BY-SA", cred), "Two images: one CC0 or CC BY, one CC BY-SA", "record them in W03/image-credits.md")
    r.check(len(re.findall(r"https?://\S+", cred)) >= 3, "Links for both images and the all-rights-reserved one", "give the page link for each image")
    ai = _txt(base / "ai-source-check.md")
    r.check(re.search(r"does not exist|not found|doesn't exist", ai, re.I) or re.search(r"exists", ai, re.I), "AI source check table present", "write W03/ai-source-check.md")
    r.check(len(re.findall(r"(?im)^\|.*(exists|does not exist|different)", ai)) >= 3, "Each AI source marked exists / does not exist / says something different",
            "one table row per source the AI gave")
    pdf = _first(base, "*_safety-leaflet_kfl.pdf")
    r.check(pdf and NAME_RULE.match(pdf.name) and pdf.read_bytes()[:5] == b"%PDF-", "Leaflet PDF named YYYY-MM-DD_safety-leaflet_kfl.pdf", "export as PDF with the KFL name rule")
    return r


def w05_m1() -> Report:
    r = Report("Week 5, Mission 1: Hands on the keyboard")
    base = lil_home() / "W05"
    t = _txt(base / "keyboard-times.md")
    mouse = re.search(r"mouse\D*(\d+(?:\.\d+)?)", t, re.I)
    keys = re.search(r"keyboard\D*(\d+(?:\.\d+)?)", t, re.I)
    if r.check(mouse and keys, "Mouse and keyboard times recorded", "write W05/keyboard-times.md: 'mouse: N seconds', 'keyboard: N seconds'"):
        r.check(float(keys.group(1)) < float(mouse.group(1)), "Keyboard faster than mouse", "practise the shortcuts and time it again")
    shots = [p for p in base.glob("*.png") if NAME_RULE.match(p.name)] + [p for p in base.glob("*.jpg") if NAME_RULE.match(p.name)]
    r.check(shots, "Screenshot saved and named by the file rule", "save it as YYYY-MM-DD_booking-error_kfl.png")
    rep = _txt(base / "it-report.md")
    r.check(all(re.search(w, rep, re.I) for w in ("doing", "expected", "happened")) and "KFL-104" in rep, "IT report: doing, expected, happened, with the error text",
            "copy the exact error text (it starts with 'Error KFL-104')")
    card = _txt(base / "shortcut-card.md")
    r.check(len(set(re.findall(r"(?i)\b(?:ctrl|alt|shift|win|super|cmd)\s*\+\s*[\w\-]+", card))) >= 10, "Shortcut card has ten shortcuts", "write W05/shortcut-card.md")
    r.info("Your tutor checks that the phone number is hidden in the screenshot.")
    return r


def w05_m2() -> Report:
    from .filemakers import HANDBOOK
    r = Report("Week 5, Mission 2: Documents that look professional")
    base = lil_home() / "W05"
    odts = [p for p in base.glob("*.odt") if NAME_RULE.match(p.name)] if base.exists() else []
    if not r.check(odts, "Edited handbook saved as .odt named by the file rule", "save as YYYY-MM-DD_driver-handbook_kfl.odt"):
        return r
    try:
        with _zipfile.ZipFile(odts[0]) as z:
            content = z.read("content.xml").decode("utf-8", "replace")
            styles = z.read("styles.xml").decode("utf-8", "replace")
    except (KeyError, _zipfile.BadZipFile):
        r.check(False, "The .odt opens", "save from LibreOffice Writer as ODF Text Document")
        return r
    def heads(level):
        return [re.sub(r"<[^>]+>", "", m).strip() for m in re.findall(rf'<text:h[^>]*text:outline-level="{level}"[^>]*>(.*?)</text:h>', content, re.S)]
    h1, h2 = heads(1), heads(2)
    need1 = [a for a, _ in HANDBOOK]
    need2 = [b for _, bs in HANDBOOK for b in bs]
    r.check(all(any(n in h for h in h1) for n in need1), f"All 7 chapter titles are Heading 1 ({len(h1)} found)", "apply the Heading 1 style to each chapter title")
    r.check(all(any(n in h for h in h2) for n in need2), f"All 14 section titles are Heading 2 ({len(h2)} found)", "apply the Heading 2 style to each section title")
    auto_bold = set(re.findall(r'<style:style style:name="([^"]+)"[^>]*style:family="paragraph"[^>]*>(?:(?!</style:style>).)*fo:font-weight="bold"', content, re.S))
    used = set(re.findall(r'<text:h text:style-name="([^"]+)"', content))
    r.check(not (used & auto_bold), "No hand formatting on headings", "clear direct formatting (Ctrl+M) on headings; change the style instead")
    toc = re.search(r"<text:table-of-content\b.*?<text:index-body>(.*?)</text:index-body>", content, re.S)
    toc_text = re.sub(r"<[^>]+>", " ", toc.group(1)) if toc else ""
    r.check(toc and all(a in toc_text for a, _ in HANDBOOK), "Automatic table of contents present and updated",
            "Insert > Table of Contents and Index; then Update")
    r.check("<text:page-number" in styles, "Page number field in the footer", "Insert > Header and Footer > Footer, then Insert > Field > Page Number")
    tabs = re.findall(r"<table:table .*?</table:table>", content, re.S)
    r.check(len([t for t in tabs if "<table:table-header-rows>" in t]) >= 3, f"Three real tables with header rows ({len(tabs)} tables)", "Table > Convert > Text to Table; mark the first row as heading")
    frames = re.findall(r"<draw:frame.*?</draw:frame>", content, re.S)
    alt = [f for f in frames if re.search(r"<svg:(title|desc)>[^<]{3,}", f)]
    r.check(len(alt) >= 2, f"Both images have alt text ({len(alt)})", "right-click the image > Properties > Options > Alternative (Text only)")
    pdf = [p for p in base.glob("*.pdf") if NAME_RULE.match(p.name)]
    r.check(pdf and pdf[0].read_bytes()[:5] == b"%PDF-", "PDF exported and named by the rule", "File > Export as PDF")
    return r


def w06_m1() -> Report:
    r = Report("Week 6, Mission 1: Install what you can trust")
    base = lil_home() / "W06"
    log = _txt(base / "install-log.md")
    hashes = re.findall(r"\b[0-9a-fA-F]{64}\b", log)
    low = [h.lower() for h in hashes]
    r.check(len(low) >= 2 and any(low.count(h) >= 2 for h in low), "Kit SHA-256 computed and matches the published hash", "record both hashes in W06/install-log.md")
    r.check(len(re.findall(r"(?i)\bremoved\b", log)) >= 2, "Two removals recorded with reasons", "write a line 'removed: NAME, because ...' for each")
    doc = _txt(base / "doctor-report.txt")
    r.check("LIL Workstation doctor" in doc, "doctor report saved", "run: lil-check doctor > W06/doctor-report.txt")
    rec = _txt(base / "build-record.md")
    sw = re.search(r"## 2\. Software(.*?)\n## ", rec, re.S)
    rows = [l for l in (sw.group(1).splitlines() if sw else []) if l.startswith("|") and not re.match(r"\|\s*(Program|-)", l)]
    filled = [l for l in rows if len([c for c in l.strip("|").split("|") if c.strip()]) >= 3]
    r.check(len(filled) >= 5, f"Software table: {len(filled)} programs with version and source (need 5)", "browser, LibreOffice, password manager, VLC, and the publisher download")
    return r


CHECKS.update({"w02-m2": w02_m2, "w02-m3": w02_m3, "w03-m3": w03_m3, "w05-m1": w05_m1, "w05-m2": w05_m2, "w06-m1": w06_m1})
