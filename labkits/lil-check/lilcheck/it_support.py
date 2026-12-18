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



# ---------- U2: hardware and the troubleshooting method ----------
METHOD = [("A", "Identify the problem: ask questions, reproduce it, note what changed"),
          ("B", "Form a theory of the most likely cause, simplest first"),
          ("C", "Test the theory; if it fails, form a new one or escalate"),
          ("D", "Plan the fix and its risks, and get approval if needed"),
          ("E", "Implement the fix"),
          ("F", "Verify the whole system works and the user is happy; prevent a repeat"),
          ("G", "Document findings, actions and outcome in the ticket")]
METHOD_SHUFFLED = ["E", "B", "G", "A", "F", "D", "C"]
LOG_FIELDS = ["symptom", "theory", "test", "result", "fix", "verified"]

# id, cause, evidence text
CASES = [
    ("PC-DSP-01", "failing_disk", "User: PC very slow, freezes when saving orders.\nSMART: Reallocated_Sector_Ct raw 1520; Current_Pending_Sector raw 64; overall: FAILING_NOW\nEvent log: Disk 0 has a bad block (Event 7) x 37 in 2 days\nCPU temperature 54 C; RAM test passed; disk 41% full"),
    ("PC-DSP-02", "overheating", "User: PC switches off after about 20 minutes of work, mostly in the afternoon.\nHardware monitor: CPU 98 C, thermal throttling active; CPU fan 0 RPM\nEvent log: Kernel-Power 41 after each shutdown; no disk errors\nSMART OK; RAM test passed; inside the case: thick dust on heatsink"),
    ("PC-FIN-03", "bad_ram", "User: random blue screens, different programs each time.\nBlue screen codes: MEMORY_MANAGEMENT, PAGE_FAULT_IN_NONPAGED_AREA\nWindows Memory Diagnostic: hardware problems were detected (module in slot 2)\nCPU 51 C; SMART OK; disk 30% full"),
    ("PC-HR-04", "power_supply", "User: PC turns off when the scanner and second monitor are both in use.\nPSU label: 250 W; added parts this year: graphics card (needs 300 W total system)\nHardware monitor: 12 V rail drops to 10.9 V under load\nCPU 55 C; SMART OK; RAM test passed"),
    ("PC-OPS-05", "driver", "User: screen goes black for a second every few minutes since yesterday.\nUpdate history: display adapter driver updated yesterday 16:10\nEvent log: Display driver stopped responding and has recovered (Event 4101) x 52 since 16:12\nProblem stops in Safe Mode; CPU 49 C; SMART OK"),
    ("PC-CALL-06", "full_disk", "User: everything is slow, cannot save the call recording.\nDisk C: 237.5 GB of 238.4 GB used (99.6%)\nTemp folder: 41 GB; Downloads: 88 GB of old recordings\nCPU 47 C; SMART OK; RAM test passed; no errors in event log"),
    ("PC-REC-07", "loose_cable", "User: monitor says No Signal; PC power light is on and fan is running.\nMonitor works with a laptop; PC beeps normally at start\nVGA cable at PC end is half out of the port; screws not fastened\nNo recent changes"),
]
CAUSES = sorted({c for _, c, _ in CASES})

# id, os line, cpu line, ram line, storage line
SYSINFO = [
    ("ACC-01", "OS Name: Microsoft Windows 11 Pro", "Processor: Intel Core i5-1235U, 10 cores, 12 logical processors", "Total Physical Memory: 16,086 MB", "Disk: NVMe SSD 476 GB"),
    ("ACC-02", "OS Name: Microsoft Windows 10 Pro", "Processor: Intel Core i3-7100, 2 cores, 4 logical processors", "Total Physical Memory: 8,192 MB", "Disk: HDD 931 GB (7200 rpm)"),
    ("ACC-03", "PRETTY_NAME=\"Ubuntu 24.04 LTS\"", "CPU(s): 4  Model name: AMD Ryzen 3 3200G  Core(s) per socket: 4", "MemTotal: 7,995,000 kB", "sda  SATA SSD  ROTA=0  447 GB"),
    ("ACC-04", "OS Name: Microsoft Windows 11 Pro", "Processor: Intel Core i7-8700, 6 cores, 12 logical processors", "Total Physical Memory: 4,096 MB", "Disk: SATA SSD 238 GB"),
    ("ACC-05", "PRETTY_NAME=\"Ubuntu 22.04.4 LTS\"", "CPU(s): 2  Model name: Intel Celeron N4020  Core(s) per socket: 2", "MemTotal: 3,903,000 kB", "mmcblk0  eMMC  ROTA=0  58 GB"),
    ("ACC-06", "OS Name: Microsoft Windows 11 Pro", "Processor: AMD Ryzen 5 5600G, 6 cores, 12 logical processors", "Total Physical Memory: 16,384 MB", "Disk: NVMe SSD 953 GB; HDD 1863 GB"),
]
# expected: cores, ram_gb (rounded), main storage type, meets spec (>=4 cores, >=8 GB, SSD system disk)
INVENTORY = {"ACC-01": (10, 16, "ssd", "yes"), "ACC-02": (2, 8, "hdd", "no"), "ACC-03": (4, 8, "ssd", "yes"),
             "ACC-04": (6, 4, "ssd", "no"), "ACC-05": (2, 4, "emmc", "no"), "ACC-06": (6, 16, "ssd", "yes")}


def incident_history():
    rows, n = [], 0
    pcs = [("DSP-01", "KFL-DT300", "Dispatch"), ("DSP-02", "KFL-DT300", "Dispatch"), ("DSP-03", "KFL-DT300", "Dispatch"),
           ("FIN-01", "KFL-DT500", "Finance"), ("HR-01", "KFL-DT500", "HR"), ("CALL-02", "KFL-LT14", "Call centre")]
    for month in (1, 2, 3):
        for day in range(2, 28, 3):
            n += 1
            pc, model, dept = pcs[n % 3] if n % 4 else pcs[3 + n % 3]
            restart = model == "KFL-DT300"
            hour = 14 + n % 3 if restart else 9 + n % 6
            sym = "PC restarted by itself, unsaved work lost" if restart else ["Printer not found", "Forgot password", "Outlook slow"][n % 3]
            rows.append([f"2027-{month:02d}-{day:02d} {hour:02d}:{(n * 7) % 60:02d}", pc, model, dept, sym])
    return rows


def seed_m2():
    made, b = [], mod(2)
    _put(b / "method-steps.csv", _csv(["letter", "step"], [(x, dict(METHOD)[x]) for x in METHOD_SHUFFLED]), made)
    for pc, os_, cpu, ram, disk in SYSINFO:
        _put(b / "sysinfo" / f"{pc}.txt", f"Host: {pc}\n{os_}\n{cpu}\n{ram}\n{disk}\n", made)
    for cid, _, ev in CASES:
        _put(b / "cases" / f"{cid}.txt", f"Case {cid}\n{ev}\n", made)
    _put(b / "incident-history.csv", _csv(["opened", "pc", "model", "department", "symptom"], incident_history()), made)
    _put(b / "dispatch-temps.csv", _csv(["time", "pc", "room_c", "cpu_c"], [(f"2027-03-1{d} {h:02d}:00", f"DSP-0{1 + d % 3}", 27 + h // 4, 61 + (h - 8) * 4)
                                                                         for d in range(5) for h in range(8, 17)]), made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def _entries(text):
    return [m.group(1) for m in re.finditer(r"(?ms)^##\s+.*?$\n(.*?)(?=^##\s|\Z)", text)]


def _has_fields(entry):
    return all(re.search(rf"(?im)^\s*[-*]?\s*\**{f}\**\s*:\s*\S", entry) for f in LOG_FIELDS)


def its_m2_m1():
    r = Report("IT Support U2 Mission 1: The troubleshooting method")
    t = _txt(mod(2) / "method-order.txt")
    got = re.findall(r"[A-G]", t.upper())
    r.check(got == [x for x, _ in METHOD], "Seven steps in the right order", "write ITS/M2/method-order.txt with the letters in order, e.g. A,B,...")
    e = _entries(_txt(mod(2) / "first-log.md"))
    r.check(len(e) >= 1 and _has_fields(e[0]), "Log entry has Symptom, Theory, Test, Result, Fix and Verified", "write ITS/M2/first-log.md with a ## heading and the six fields")
    return r


def _ram(v):
    try:
        return int(round(float(str(v).replace(",", ""))))
    except ValueError:
        return None


def its_m2_m2():
    r = Report("IT Support U2 Mission 2: Inside the computer")
    rows = _rows(r, mod(2) / "inventory.csv", "write ITS/M2/inventory.csv (id,cpu_cores,ram_gb,storage_type,meets_spec)")
    got = {x.get("id", "").upper(): x for x in rows}
    ok = sum(_ram(got.get(i, {}).get("cpu_cores")) == c and _ram(got.get(i, {}).get("ram_gb")) == g and _norm(got.get(i, {}).get("storage_type")) == s
             for i, (c, g, s, _) in INVENTORY.items())
    r.check(ok >= 5, f"Cores, RAM and storage type right for {ok}/6 PCs (need 5)", "physical cores, RAM in GB (1 GB = 1024 MB), ssd/hdd/emmc")
    spec = sum(_norm(got.get(i, {}).get("meets_spec")) == m for i, (*_, m) in INVENTORY.items())
    r.check(spec == 6, f"Spec decision right for {spec}/6", "spec: 4+ cores, 8+ GB RAM, SSD system disk")
    t = _txt(mod(2) / "my-device.md")
    r.check(re.search(r"(?i)\b\d+\s*GB\b", t) and re.search(r"(?i)cores?", t) and len(t.split()) >= 40, "Your own device recorded (40+ words)",
            "run lil-check its-sysinfo and describe your own device in ITS/M2/my-device.md")
    return r


def its_m2_m3():
    r = Report("IT Support U2 Mission 3: Disks, memory, power and heat")
    rows = _rows(r, mod(2) / "diagnosis.csv", "write ITS/M2/diagnosis.csv (id,cause,evidence)")
    got = {x.get("id", "").upper(): x for x in rows}
    ok = sum(_norm(got.get(i, {}).get("cause")) == c for i, c, _ in CASES)
    r.check(ok >= 6, f"Causes right: {ok}/7 (need 6)", "causes: " + ", ".join(CAUSES))
    r.check(rows and all(len(got.get(i, {}).get("evidence", "")) >= 15 for i, _, _ in CASES), "Evidence quoted for every case",
            "name the reading or log line that proves it")
    return r


def its_m2_m4():
    r = Report("IT Support U2 Mission 4: Troubleshooting log and problem record (module proof)")
    e = _entries(_txt(mod(2) / "troubleshooting-log.md"))
    good = sum(_has_fields(x) for x in e)
    r.check(good >= 5, f"Five or more complete log entries ({good})", "ITS/M2/troubleshooting-log.md: one ## entry per fault with the six fields")
    t = _txt(mod(2) / "problem-record.md")
    heads = [h.lower() for h in re.findall(r"(?m)^##\s+(.+?)\s*$", t)]
    need = ["summary", "affected", "root cause", "workaround", "permanent fix"]
    r.check(all(any(h.startswith(n) for h in heads) for n in need), "Problem record has Summary, Affected, Root cause, Workaround, Permanent fix",
            "write ITS/M2/problem-record.md with those headings")
    r.check("dt300" in t.lower().replace("-", ""), "Names the affected model", "which model do all the restarts share?")
    r.check(re.search(r"(?i)overheat|temperature|heat|dust|cooling", t), "Root cause is heat-related", "compare restart times with dispatch-temps.csv")
    return r


def sysinfo_cli(argv):
    """Print a short description of this computer (stdlib only)."""
    import os
    import platform
    import shutil
    ram = None
    try:
        if hasattr(os, "sysconf") and "SC_PHYS_PAGES" in os.sysconf_names:
            ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        elif platform.system() == "Windows":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("t", ctypes.c_ulonglong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(6)]
            m = MS()
            m.l = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            ram = m.t
    except (OSError, ValueError, AttributeError):
        ram = None
    disk = shutil.disk_usage(os.path.abspath(os.sep))
    print(f"OS:           {platform.system()} {platform.release()} ({platform.version()})")
    print(f"Machine:      {platform.machine()}")
    print(f"Processor:    {platform.processor() or 'see your system settings'}")
    print(f"Logical CPUs: {os.cpu_count()}")
    print(f"RAM:          {ram / 2**30:.1f} GB" if ram else "RAM:          not available; see your system settings")
    print(f"System disk:  {disk.total / 2**30:.0f} GB total, {disk.free / 2**30:.0f} GB free")
    return 0


SEEDS = {"its-m1": seed_m1, "its-m2": seed_m2}
CHECKS = {"its-m1-m1": its_m1_m1, "its-m1-m2": its_m1_m2, "its-m1-m3": its_m1_m3, "its-m1-m4": its_m1_m4,
          "its-m2-m1": its_m2_m1, "its-m2-m2": its_m2_m2, "its-m2-m3": its_m2_m3, "its-m2-m4": its_m2_m4}
