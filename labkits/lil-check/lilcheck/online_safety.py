"""Online Safety for Everyone: lab seeds and checks. Files live in Documents/LIL/OS/W0n."""
import csv
import io
import re

from .checks import _csv_rows, _no_secrets
from .paths import data_bytes, lil_home, load
from .report import Report
from .seeds import _eml

PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d \-]{7,}\d)(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
BLANK = re.compile(r'(\w+): ""')


def week(n):
    return lil_home() / "OS" / f"W0{n}"


def _put(path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return False
    path.write_bytes(data)
    return True


def _csv_bytes(header, rows):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue().encode("utf-8")


def _strip_key(raw_name, key_col, new_cols):
    rows = list(csv.DictReader(io.StringIO(data_bytes(raw_name).decode("utf-8").strip() + "\n")))
    keep = [c for c in rows[0] if c != key_col]
    return _csv_bytes(keep + new_cols, [[r[c] for c in keep] + [""] * len(new_cols) for r in rows])


def _key(raw_name, key_col):
    return {r["id"]: r[key_col] for r in csv.DictReader(io.StringIO(data_bytes(raw_name).decode("utf-8").strip() + "\n"))}


def _report_made(base, made):
    return f"{base}: created {', '.join(made) if made else 'nothing new (files already there)'}"


def seed_os_w01():
    b, made = week(1), []
    for name, dst in [("os-w01-password-audit.csv", "password-audit.csv"), ("os-w01-kfl-accounts.csv", "kfl-accounts.csv"),
                      ("os-w01-mfa-guide-template.md", "mfa-guide-template.md"), ("os-w01-mfa-record.yaml", "mfa-record.yaml")]:
        if _put(b / dst, data_bytes(name)):
            made.append(dst)
    return _report_made(b, made)


def seed_os_w02():
    from datetime import datetime, timezone
    b, made = week(2), []
    emails = load("os-w02-emails.json")["emails"]
    for i, e in enumerate(emails):
        when = datetime(2027, 2, 1, 8, i, tzinfo=timezone.utc)
        if _put(b / "emails" / f"{e['id']}.eml", _eml(e["from"], "you@kfl.example", e["subject"], e["body"], when)):
            made.append(f"emails/{e['id']}.eml")
    files = {
        "email-sort.csv": _csv_bytes(["id", "subject", "verdict", "signs", "link_domain"], [[e["id"], e["subject"], "", "", ""] for e in emails]),
        "messages-sort.csv": _csv_bytes(["id", "text", "verdict", "pattern"],
                                        [[m["id"], m["text"], "", ""] for m in load("os-w02-messages.json")["messages"]]),
        "mobile-money-cases.csv": _strip_key("os-w02-mobile-money-cases.csv", "fraud_type_key", ["fraud_type", "stopping_point", "correct_action"]),
        "clicked-scenarios.csv": _strip_key("os-w02-clicked-scenarios.csv", "first_action_key", ["action_1", "action_2", "action_3"]),
        "clicked-card-template.md": data_bytes("os-w02-clicked-card-template.md"),
        "README.txt": (b"Practice files for Online Safety week 2. All invented.\n"
                       b"verdict: phishing or legitimate (emails), scam or safe (messages).\n"
                       b"signs: numbers 1-6 separated by spaces. pattern: parcel, prize-job, new-number, account-suspended, code-request, mobile-money, none.\n"),
    }
    for name, data in files.items():
        if _put(b / name, data):
            made.append(name)
    return _report_made(b, made)


def seed_os_w03():
    b, made = week(3), []
    for name, dst in [("os-w03-phone-checklist.yaml", "phone-checklist.yaml"), ("os-w03-browser-record.yaml", "browser-record.yaml"),
                      ("os-w03-scareware-demo.html", "scareware-demo.html"), ("os-w03-social-checkup.yaml", "social-checkup.yaml")]:
        if _put(b / dst, data_bytes(name)):
            made.append(dst)
    if _put(b / "practice-posts.csv", _strip_key("os-w03-practice-posts.csv", "key", ["verdict", "why"])):
        made.append("practice-posts.csv")
    return _report_made(b, made)


def seed_os_w04():
    b, made = week(4), []
    for name, dst in [("os-w04-backup-record.yaml", "backup-record.yaml"), ("os-w04-recovery-sheet-template.md", "recovery-sheet.md"),
                      ("os-w04-consent-note.md", "consent-note.md"), ("os-w04-safety-assessment.yaml", "safety-assessment.yaml"),
                      ("os-w04-safety-plan-template.md", "safety-plan.md")]:
        if _put(b / dst, data_bytes(name)):
            made.append(dst)
    return _report_made(b, made)


SEEDS = {"os-w01": seed_os_w01, "os-w02": seed_os_w02, "os-w03": seed_os_w03, "os-w04": seed_os_w04}


# ---------- helpers ----------
def _norm(v):
    return re.sub(r"[^a-z0-9]", "", (v or "").lower())


def _sheet(r, path, seed):
    if not r.check(path.is_file(), f"{path.name} exists", f"run: lil-check seed {seed}"):
        return None
    return {row.get("id", "").strip(): {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in _csv_rows(path)}


def _yaml_complete(r, path, seed, label):
    if not r.check(path.is_file(), f"{label} exists", f"run: lil-check seed {seed}"):
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    blanks = sorted(set(BLANK.findall(text)))
    r.check(not blanks, f"{label}: every item answered", "answer: " + ", ".join(blanks[:6]))
    return text


def _md_filled(r, path, seed, label, min_words=60):
    if not r.check(path.is_file(), f"{label} exists", f"run: lil-check seed {seed}"):
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    words = len(re.sub(r"[#|*\-]", " ", text).split())
    r.check(words >= min_words, f"{label} is filled in ({words} words)", f"write at least {min_words} words")
    return text


# ---------- week 1 ----------
def os_w01_m1():
    r = Report("Online Safety W1 M1: How passwords are stolen")
    got = _sheet(r, week(1) / "password-audit.csv", "os-w01")
    if got is None:
        return r
    key = {str(k): v for k, v in load("os-w01-audit-key.json")["key"].items()}
    right = sum(1 for k, v in key.items() if _norm(got.get(k, {}).get("likely_attack")) == _norm(v))
    r.check(right >= 10, f"Attack routes correct: {right}/12 (need 10)", "use: guessing, cracking, reuse or strong")
    whys = [k for k in key if len(got.get(k, {}).get("why", "").split()) < 3]
    r.check(not whys, "Every row has a reason", "add a short reason for rows " + ", ".join(whys[:5]))
    return r


def os_w01_m2():
    r = Report("Online Safety W1 M2: Password manager")
    path = week(1) / "vault-entries.csv"
    got = _sheet(r, path, "os-w01")
    if got is None:
        return r
    rows = _csv_rows(path)
    cols = {c.strip().lower() for c in (rows[0].keys() if rows else [])}
    r.check(not any("pass" in c for c in cols), "No password column in the export", "delete the password column before saving")
    titles = {_norm(x["title"]) for x in csv.DictReader(io.StringIO(data_bytes("os-w01-kfl-accounts.csv").decode()))}
    have = {_norm(x.get("title") or x.get("Title") or "") for x in rows}
    r.check(titles <= have, f"All 12 practice accounts present ({len(titles & have)}/12)", "add the missing practice accounts")
    _no_secrets(r, [path])
    return r


def os_w01_m3():
    r = Report("Online Safety W1 M3: MFA everywhere")
    _yaml_complete(r, week(1) / "mfa-record.yaml", "os-w01", "MFA record")
    guide = _md_filled(r, week(1) / "mfa-guide-template.md", "os-w01", "Staff MFA guide", 120)
    if guide:
        r.check(re.search(r"(?i)recovery", guide) and re.search(r"(?i)app|passkey", guide), "Guide covers methods and recovery codes", "explain which method and how to keep recovery codes")
    _no_secrets(r, [week(1) / "mfa-record.yaml", week(1) / "mfa-guide-template.md"])
    codes = [p.name for p in (week(1) / "mfa-record.yaml", week(1) / "mfa-guide-template.md")
             if p.is_file() and re.search(r"\b\d{6}\b|\b[a-z0-9]{4}-[a-z0-9]{4}\b", p.read_text(encoding="utf-8", errors="replace"), re.I)]
    r.check(not codes, "No codes that look like MFA or recovery codes", "remove codes from: " + ", ".join(codes))
    return r


# ---------- week 2 ----------
def os_w02_m1():
    r = Report("Online Safety W2 M1: Anatomy of a phishing email")
    got = _sheet(r, week(2) / "email-sort.csv", "os-w02")
    if got is None:
        return r
    emails = load("os-w02-emails.json")["emails"]
    right = sum(1 for e in emails if _norm(got.get(e["id"], {}).get("verdict")) == _norm(e["verdict"]))
    r.check(right >= 9, f"Verdicts correct: {right}/10 (need 9)", "re-read sender, link and request in the ones you doubt")
    doms = [e for e in emails if e["link_domain"] and e["verdict"] == "phishing"]
    dom_ok = sum(1 for e in doms if _norm(e["link_domain"]) in _norm(got.get(e["id"], {}).get("link_domain")))
    r.check(dom_ok == len(doms), f"Real link domains found: {dom_ok}/{len(doms)}", "the real domain is just before the first single slash")
    nosigns = [e["id"] for e in emails if e["verdict"] == "phishing" and not re.search(r"[1-6]", got.get(e["id"], {}).get("signs", ""))]
    r.check(not nosigns, "Warning signs listed for every phishing email", "add sign numbers for " + ", ".join(nosigns))
    return r


def os_w02_m2():
    r = Report("Online Safety W2 M2: SMS and WhatsApp scams")
    got = _sheet(r, week(2) / "messages-sort.csv", "os-w02")
    if got is None:
        return r
    msgs = load("os-w02-messages.json")["messages"]
    v = sum(1 for m in msgs if _norm(got.get(m["id"], {}).get("verdict")) == _norm(m["verdict"]))
    p = sum(1 for m in msgs if _norm(got.get(m["id"], {}).get("pattern")) == _norm(m["pattern"]))
    r.check(v >= 18, f"Verdicts correct: {v}/20 (need 18)", "look again at codes, PINs, fees and new numbers")
    r.check(p >= 15, f"Patterns correct: {p}/20 (need 15)", "patterns are listed in README.txt")
    return r


MM_WORDS = {"wrong-transfer": r"wrong|mistake", "fake-customer-care": r"care|customer|support", "sim-swap": r"sim",
            "fake-agent": r"agent", "fake-promotion-ussd": r"promo|prize|ussd|dial", "impersonation": r"imperson|relative|new number|family",
            "fake-payment-proof": r"screenshot|proof|fake payment", "otp-theft": r"otp|one.time|code"}
ACT_WORDS = {"change-password-from-safe-device": r"password", "disconnect-and-report": r"disconnect|unplug|offline|network|wi-?fi",
             "call-provider-official-number": r"call|provider|bank|freeze|block", "close-and-report": r"close|report"}


def os_w02_m3():
    r = Report("Online Safety W2 M3: Mobile money fraud")
    got = _sheet(r, week(2) / "mobile-money-cases.csv", "os-w02")
    if got is None:
        return r
    key = _key("os-w02-mobile-money-cases.csv", "fraud_type_key")
    right = sum(1 for k, t in key.items() if re.search(MM_WORDS[t], got.get(k, {}).get("fraud_type", ""), re.I))
    r.check(right >= 7, f"Fraud types recognised: {right}/8 (need 7)", "name the trick: wrong transfer, fake care, SIM swap, fake agent...")
    gaps = [k for k in key if not (got.get(k, {}).get("stopping_point") and got.get(k, {}).get("correct_action"))]
    r.check(not gaps, "Stopping point and action written for every case", "complete cases " + ", ".join(gaps))
    return r


def os_w02_m4():
    r = Report("Online Safety W2 M4: If you clicked")
    got = _sheet(r, week(2) / "clicked-scenarios.csv", "os-w02")
    if got is None:
        return r
    key = _key("os-w02-clicked-scenarios.csv", "first_action_key")
    right = sum(1 for k, a in key.items() if re.search(ACT_WORDS[a], got.get(k, {}).get("action_1", ""), re.I))
    r.check(right >= 5, f"Right first action: {right}/6 (need 5)", "malware: disconnect; money: call the provider; password: change it from a safe device")
    card = _md_filled(r, week(2) / "clicked-card-template.md", "os-w02", "'I clicked' card", 100)
    if card:
        r.check(re.search(r"(?im)^Report to:\s*\S", card), "Card names who to report to", "fill the 'Report to:' line")
    return r


# ---------- week 3 ----------
def _w3(name, title, files):
    def check():
        r = Report(f"Online Safety W3: {title}")
        for f, label in files:
            if f.endswith(".yaml"):
                _yaml_complete(r, week(3) / f, "os-w03", label)
            elif f.endswith(".md"):
                _md_filled(r, week(3) / f, "os-w03", label, 40)
        _no_secrets(r, [week(3) / f for f, _ in files])
        return r
    check.__name__ = name
    return check


def os_w03_m3():
    r = Report("Online Safety W3 M3: Social media and oversharing")
    _yaml_complete(r, week(3) / "social-checkup.yaml", "os-w03", "Social media check-up")
    got = _sheet(r, week(3) / "practice-posts.csv", "os-w03")
    if got is not None:
        key = _key("os-w03-practice-posts.csv", "key")
        right = sum(1 for k, v in key.items() if _norm(got.get(k, {}).get("verdict")) == _norm(v))
        r.check(right >= 9, f"Posts classified correctly: {right}/10 (need 9)", "use ok or overshare")
    return r


# ---------- week 4 ----------
def _anonymised(r, paths):
    leaks = []
    for p in paths:
        if p.is_file():
            t = p.read_text(encoding="utf-8", errors="replace")
            phones = [m for m in PHONE.findall(t) if len(re.sub(r"\D", "", m)) >= 9 and not DATE.fullmatch(m.strip())]
            if phones or EMAIL.search(t):
                leaks.append(p.name)
    r.check(not leaks, "No phone numbers or email addresses (anonymised)", "remove contact details from: " + ", ".join(leaks))


def os_w04_m2():
    r = Report("Online Safety W4 M2: Lost phone and hacked account")
    sheet = _md_filled(r, week(4) / "recovery-sheet.md", "os-w04", "Recovery sheet", 40)
    if sheet:
        r.check(re.search(r"(?i)IMEI[^|\n]*\|\s*\d{14,16}", sheet), "IMEI recorded", "dial *#06# and copy the 15-digit number")
        r.check(len(re.findall(r"(?i)https?://|website|sim pack", sheet)) >= 2, "Sources of official numbers recorded", "say where each number came from")
    _no_secrets(r, [week(4) / "recovery-sheet.md"])
    return r


def os_w04_project():
    r = Report("Online Safety course project: safety plan")
    b = week(4)
    consent = b / "consent-note.md"
    c = consent.read_text(encoding="utf-8", errors="replace") if consent.is_file() else ""
    r.check(re.search(r"(?im)^Agreed[^\n]*:\s*\S", c), "Consent recorded", "write initials or 'verbal consent given' and the date on the Agreed line")
    _yaml_complete(r, b / "safety-assessment.yaml", "os-w04", "Safety assessment")
    plan = _md_filled(r, b / "safety-plan.md", "os-w04", "Safety plan", 120)
    if plan:
        rules = plan.split("Three rules to remember", 1)[-1]
        r.check(len(re.findall(r"(?m)^\s*[123]\.\s*\S", rules)) >= 3, "Three rules written", "write the three rules")
        r.check(re.search(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}", plan.split("Next steps", 1)[-1]), "Next steps are dated", "add a date to each next step")
    _anonymised(r, [b / "safety-assessment.yaml", b / "safety-plan.md"])
    _no_secrets(r, [b / "safety-assessment.yaml", b / "safety-plan.md"])
    r.info("Your tutor reviews the plan and the five-minute explainer against the course rubric.")
    return r


CHECKS = {
    "os-w01-m1": os_w01_m1, "os-w01-m2": os_w01_m2, "os-w01-m3": os_w01_m3,
    "os-w02-m1": os_w02_m1, "os-w02-m2": os_w02_m2, "os-w02-m3": os_w02_m3, "os-w02-m4": os_w02_m4,
    "os-w03-m1": _w3("os_w03_m1", "Phone settings and permissions", [("phone-checklist.yaml", "Phone checklist")]),
    "os-w03-m2": _w3("os_w03_m2", "Browser privacy", [("browser-record.yaml", "Browser record")]),
    "os-w03-m3": os_w03_m3,
    "os-w03-m4": _w3("os_w03_m4", "Public Wi-Fi", [("wifi-rules.md", "Wi-Fi rules")]),
    "os-w04-m1": lambda: _single_yaml("Online Safety W4 M1: Backups and updates", week(4) / "backup-record.yaml"),
    "os-w04-m2": os_w04_m2,
    "os-w04-project": os_w04_project,
}


def _single_yaml(title, path):
    r = Report(title)
    _yaml_complete(r, path, "os-w04", path.name)
    _no_secrets(r, [path])
    return r
