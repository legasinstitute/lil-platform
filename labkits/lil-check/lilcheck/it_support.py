"""IT Support: service desk practice data and checks. Files live in Documents/LIL/ITS/<module>.
KFL's Accra office and everyone in it are invented for practice."""
import csv
import io
import re
from datetime import datetime, timedelta

from .paths import lil_home
from .report import Report


def mod(n):
    return lil_home() / "ITS" / f"M{n}"


def _put(path, text, made):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(text, encoding="utf-8", newline="\n")
        made.append(path.name)


def _csv(header, rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()


def _rows(r, path, hint):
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


def _norm(s):
    return re.sub(r"[\s-]+", "_", str(s or "").strip().lower())


# ---------- priority ----------
MATRIX = {("high", "high"): "P1", ("high", "medium"): "P2", ("medium", "high"): "P2", ("medium", "medium"): "P3",
          ("high", "low"): "P3", ("low", "high"): "P3", ("medium", "low"): "P4", ("low", "medium"): "P4", ("low", "low"): "P4"}

# id, text, type, impact, urgency
TICKETS = [
    ("T01", "Nobody in the Accra office can open the shared drive. Dispatch cannot print today's delivery sheets.", "incident", "high", "high"),
    ("T02", "Please create an email account for Efua Asante, new finance assistant starting on Monday.", "service_request", "low", "medium"),
    ("T03", "My laptop keyboard is missing the letter E key cap. I can still type with it.", "incident", "low", "low"),
    ("T04", "The payroll system shows an error when finance tries to run this month's salaries. Payday is tomorrow.", "incident", "high", "high"),
    ("T05", "Can I have Microsoft Teams installed? I want to join a supplier's meetings next month.", "service_request", "low", "low"),
    ("T06", "Proposal: move the warehouse Wi-Fi to the new access points next weekend. Needs approval.", "change", "medium", "low"),
    ("T07", "The finance team's printer jams on every page. They have to walk to reception to print invoices.", "incident", "medium", "medium"),
    ("T08", "Reset my password please, I am locked out and cannot work on today's customer orders.", "incident", "low", "high"),
    ("T09", "Internet in the whole office is very slow since this morning. Pages load but take a minute.", "incident", "high", "medium"),
    ("T10", "Please give Kofi Boateng read access to the Operations folder for his new role.", "service_request", "low", "medium"),
    ("T11", "Update the firewall rules to allow the new tracking system's server. The vendor installs it in two weeks.", "change", "medium", "low"),
    ("T12", "One of the two monitors on my desk flickers. I am using the other one.", "incident", "low", "low"),
    ("T13", "The dispatch team's three PCs restart by themselves during the day; they lose unsaved orders each time.", "incident", "medium", "high"),
    ("T14", "Order a new headset for the call centre supervisor, the old one is worn out but works.", "service_request", "low", "low"),
    ("T15", "Customers report the KFL tracking website shows an error page. Calls to the call centre are rising fast.", "incident", "high", "high"),
    ("T16", "I need a VPN account to work from home on Fridays, starting next month.", "service_request", "low", "low"),
    ("T17", "Install the monthly Windows security updates on all office PCs this Saturday.", "change", "high", "low"),
    ("T18", "The HR team cannot open the scanned contracts folder; they need the files for an audit this afternoon.", "incident", "medium", "high"),
    ("T19", "My mouse scroll wheel is stiff.", "incident", "low", "low"),
    ("T20", "Please set up a laptop for the new sales manager arriving in three weeks.", "service_request", "low", "low"),
]

# SLA targets: response and resolution. P1 runs around the clock; P2-P4 run in business hours (Mon-Fri 08:00-17:00).
SLA = {"P1": (timedelta(minutes=15), timedelta(hours=4), False), "P2": (timedelta(minutes=30), timedelta(hours=8), True),
       "P3": (timedelta(hours=4), timedelta(hours=27), True), "P4": (timedelta(hours=8), timedelta(hours=45), True)}
OPEN, CLOSE = 8, 17


def add_business(start, delta):
    """Add a duration counted only in business hours (Mon-Fri 08:00-17:00)."""
    t, left = start, delta

    def snap(x):
        while True:
            if x.weekday() >= 5:
                x = (x + timedelta(days=7 - x.weekday())).replace(hour=OPEN, minute=0)
            elif x.hour < OPEN:
                x = x.replace(hour=OPEN, minute=0)
            elif x.hour >= CLOSE:
                x = (x + timedelta(days=1)).replace(hour=OPEN, minute=0)
            else:
                return x
    t = snap(t)
    while left > timedelta(0):
        end = t.replace(hour=CLOSE, minute=0)
        step = min(left, end - t)
        t, left = t + step, left - step
        if left > timedelta(0):
            t = snap(t)
    return t


def due(opened, prio):
    resp, res, business = SLA[prio]
    if not business:
        return opened + resp, opened + res
    return add_business(opened, resp), add_business(opened, res)


F = "%Y-%m-%d %H:%M"
# id, priority, opened, first response, resolved
CLOCKS = [("A01", "P1", "2027-03-01 09:10", "2027-03-01 09:20", "2027-03-01 12:40"),
          ("A02", "P2", "2027-03-01 16:45", "2027-03-02 08:20", "2027-03-02 15:30"),
          ("A03", "P3", "2027-03-03 10:00", "2027-03-03 15:30", "2027-03-05 11:00"),
          ("A04", "P4", "2027-03-05 15:00", "2027-03-08 09:30", "2027-03-11 16:00"),
          ("A05", "P1", "2027-03-06 22:00", "2027-03-06 22:30", "2027-03-07 01:30"),
          ("A06", "P2", "2027-03-08 07:15", "2027-03-08 08:25", "2027-03-08 17:30"),
          ("A07", "P3", "2027-03-09 13:00", "2027-03-09 16:30", "2027-03-12 13:00"),
          ("A08", "P2", "2027-03-12 14:00", "2027-03-12 14:20", "2027-03-15 13:00"),
          ("A09", "P4", "2027-03-12 11:00", "2027-03-12 18:30", "2027-03-17 10:00"),
          ("A10", "P3", "2027-03-13 10:00", "2027-03-15 09:00", "2027-03-18 09:30")]


def clock_answers():
    out = {}
    for i, p, o, fr, rs in CLOCKS:
        rd, sd = due(datetime.strptime(o, F), p)
        out[i] = (rd.strftime(F), sd.strftime(F), "yes" if datetime.strptime(fr, F) > rd or datetime.strptime(rs, F) > sd else "no")
    return out


def seed_m1():
    made, b = [], mod(1)
    _put(b / "tickets.csv", _csv(["id", "description"], [(i, t) for i, t, *_ in TICKETS]), made)
    _put(b / "sla-clocks.csv", _csv(["id", "priority", "opened", "first_response", "resolved"], CLOCKS), made)
    _put(b / "replies-to-fix.md", REPLIES, made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


REPLIES = """# Replies to fix

## R1 (ticket T08, password reset, user: Abena Mensah)
ur acct was locked bc of 5 bad pwds. reset done. dont do it again.

## R2 (ticket T09, slow internet, whole office)
We are looking into it.

## R3 (ticket T13, PCs restarting, dispatch)
Probably Windows Update or a PSU fault or overheating or malware, could be the BIOS too. Will check sometime.
"""


def its_m1_m1():
    r = Report("IT Support M1 Mission 1: Incidents, requests and priority")
    rows = _rows(r, mod(1) / "tickets-triaged.csv", "write ITS/M1/tickets-triaged.csv (id,type,impact,urgency,priority)")
    got = {x.get("id", "").upper(): x for x in rows}
    t = sum(_norm(got.get(i, {}).get("type")) == ty for i, _, ty, *_ in TICKETS)
    r.check(t >= 18, f"Ticket types right: {t}/20 (need 18)", "types: incident, service_request, change")
    iu = sum(_norm(got.get(i, {}).get("impact")) == im and _norm(got.get(i, {}).get("urgency")) == ur for i, _, _, im, ur in TICKETS)
    r.check(iu >= 16, f"Impact and urgency right: {iu}/20 (need 16)", "impact: how many people or how critical; urgency: how soon work stops")
    pr = sum(got.get(i, {}).get("priority", "").upper() == MATRIX[(_norm(got.get(i, {}).get("impact")), _norm(got.get(i, {}).get("urgency")))]
             if (_norm(got.get(i, {}).get("impact")), _norm(got.get(i, {}).get("urgency"))) in MATRIX else False for i, *_ in TICKETS)
    r.check(pr == 20, f"Priority follows the matrix from your impact and urgency: {pr}/20", "use the priority matrix exactly")
    return r


def its_m1_m2():
    r = Report("IT Support M1 Mission 2: SLA clocks")
    rows = _rows(r, mod(1) / "sla-results.csv", "write ITS/M1/sla-results.csv (id,response_due,resolve_due,breached)")
    got = {x.get("id", "").upper(): x for x in rows}
    want = clock_answers()
    ok_due = sum(got.get(i, {}).get("response_due") == a[0] and got.get(i, {}).get("resolve_due") == a[1] for i, a in want.items())
    r.check(ok_due >= 9, f"Due times right: {ok_due}/10 (need 9)", "format YYYY-MM-DD HH:MM; P2-P4 count business hours only")
    ok_b = sum(_norm(got.get(i, {}).get("breached")) == a[2] for i, a in want.items())
    r.check(ok_b == 10, f"Breaches right: {ok_b}/10", "breached = yes if either the response or the resolution was late")
    return r


def _sections(text):
    return {m.group(1).strip().lower(): m.group(2) for m in re.finditer(r"(?ms)^##\s+(R\d)\b.*?$\n(.*?)(?=^##\s|\Z)", text)}


JARGON = re.compile(r"\b(?:ur|bc|pwds?|acct|PSU|BIOS)\b")


def its_m1_m3():
    r = Report("IT Support M1 Mission 3: Writing to users")
    s = _sections(_txt(mod(1) / "replies-fixed.md"))
    r.check(all(k in s for k in ("r1", "r2", "r3")), "Three rewritten replies (## R1, ## R2, ## R3)", "write ITS/M1/replies-fixed.md with the same headings")
    body = " ".join(s.values())
    r.check(s and all(re.search(r"(?i)\b(hello|hi|dear|good (morning|afternoon))\b", v) for v in s.values()), "Each reply greets the user", "start with a greeting and their name")
    r.check(s and all(re.search(r"T\d\d", v) for v in s.values()), "Each reply quotes the ticket number", "mention the ticket number")
    r.check(not JARGON.search(body), "No text-speak or unexplained jargon", "write words in full; explain or avoid terms like PSU")
    r.check("r2" in s and re.search(r"(?i)\b(\d{1,2}[:.]\d{2}|\d{1,2} ?(am|pm)|minutes|hour)\b", s["r2"]), "R2 says when the next update will come", "give a time for the next update")
    r.check(s and all(40 <= len(v.split()) <= 160 for v in s.values()), "Each reply is 40 to 160 words", "enough to be clear, short enough to read")
    return r


KB = ["symptoms", "cause", "resolution", "applies to"]


def its_m1_m4():
    r = Report("IT Support M1 Mission 4: Knowledge base articles and the desk handbook")
    arts = sorted((mod(1) / "kb").glob("KB-*.md")) if (mod(1) / "kb").is_dir() else []
    r.check(len(arts) >= 3, f"Three or more articles in ITS/M1/kb/ ({len(arts)})", "name them KB-001-short-title.md")
    good = 0
    for a in arts:
        t = _txt(a).lower()
        heads = re.findall(r"(?m)^##\s+(.+?)\s*$", t)
        steps = len(re.findall(r"(?m)^\s*\d+\.\s+\S", t))
        good += all(any(h.startswith(k) for h in heads) for k in KB) and steps >= 3 and re.search(r"(?m)^last reviewed:\s*\d{4}-\d{2}-\d{2}", t) is not None
    r.check(arts and good == len(arts), f"Every article has Symptoms, Cause, Resolution (3+ numbered steps), Applies to, and 'Last reviewed: YYYY-MM-DD' ({good}/{len(arts)})",
            "follow the KB template")
    h = _txt(mod(1) / "desk-handbook.md").lower()
    need = ["priority", "sla", "escalat", "hours", "category"]
    r.check(all(n in h for n in need), "Desk handbook covers priority, SLA, escalation, hours and categories", "write ITS/M1/desk-handbook.md")
    r.check(len(h.split()) >= 300, f"Handbook is 300+ words ({len(h.split())})", "this is the module proof: make it usable by a new colleague")
    return r


SEEDS = {"its-m1": seed_m1}
CHECKS = {"its-m1-m1": its_m1_m1, "its-m1-m2": its_m1_m2, "its-m1-m3": its_m1_m3, "its-m1-m4": its_m1_m4}
