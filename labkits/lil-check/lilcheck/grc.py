"""GRC and Privacy: practice data and checks. Files live in Documents/LIL/GRC/G<n> and GRC/CAP.
KFL Group, its people, vendors and figures are invented for practice. Laws and frameworks are summarised in LIL's own words."""
import random
import re

from .it_support import _csv, _norm, _put, _rows, _txt
from .paths import lil_home
from .report import Report


def g(n):
    return lil_home() / "GRC" / f"G{n}"


def cap():
    return lil_home() / "GRC" / "CAP"


def _done(b, made):
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def _heads(text):
    return [h.strip().lower() for h in re.findall(r"(?m)^##\s+(.+?)\s*$", text)]


def _proof(r, path, need, words=300):
    t = _txt(path)
    hs = _heads(t)
    r.check(all(any(h.startswith(n) for h in hs) for n in need), f"{path.name} has sections: " + ", ".join(need), "use ## headings with these names")
    n = len(t.split())
    r.check(n >= words, f"{path.name} is {words}+ words ({n})", "write enough for a manager to act on it")
    return t


def _classify(r, path, want, col, need, vocab, idcol="id"):
    rows = _rows(r, path, f"write {path.relative_to(lil_home()).as_posix()} ({idcol},{col})")
    got = {x.get(idcol, "").upper(): _norm(x.get(col)) for x in rows}
    ok = sum(got.get(i.upper()) == v for i, v in want.items())
    r.check(ok >= need, f"Right: {ok}/{len(want)} (need {need})", "use: " + ", ".join(sorted(set(vocab))))
    return rows


def _seed_items(b, name, items, made, extra_cols=()):
    _put(b / name, _csv(["id", "item", *extra_cols], [(i, t, *x) for i, t, _, *x in items]), made)


# ---------- G1 governance and risk basics ----------
LINES = [("L1", "Dispatch supervisor checks every driver's delivery log each evening.", "first"),
         ("L2", "Internal audit tests whether access reviews happened last year and reports to the audit committee.", "third"),
         ("L3", "The risk team sets the risk scoring method and challenges managers' ratings.", "second"),
         ("L4", "IT administrators apply security updates to servers.", "first"),
         ("L5", "The compliance officer monitors new data protection laws and advises managers.", "second"),
         ("L6", "Finance clerks match invoices to purchase orders before payment.", "first"),
         ("L7", "Internal audit gives an independent opinion on the incident response process.", "third"),
         ("L8", "The information security manager writes the security policy and checks it is followed.", "second"),
         ("L9", "Warehouse staff lock the cage for high-value parcels at night.", "first"),
         ("L10", "An external auditor reviews KFL's financial statements.", "third")]
VOCAB = [("V1", "Criminals trying to steal mobile money PINs from customers.", "threat"),
         ("V2", "The tracker server has not been updated for six months.", "vulnerability"),
         ("V3", "Customers could lose trust and move to a competitor.", "impact"),
         ("V4", "Multi-factor authentication on email.", "control"),
         ("V5", "Ransomware could encrypt the tracker database because backups are online and writable, stopping deliveries for days.", "risk"),
         ("V6", "A flood in the Freetown depot.", "threat"),
         ("V7", "Staff can install any software on their laptops.", "vulnerability"),
         ("V8", "A fine from the data protection authority.", "impact"),
         ("V9", "Daily offline backups tested monthly.", "control"),
         ("V10", "A dishonest driver could sell customers' addresses because drivers see the full customer list, causing harm and fines.", "risk")]


def seed_g1():
    made, b = [], g(1)
    _seed_items(b, "activities.csv", LINES, made)
    _seed_items(b, "statements.csv", VOCAB, made)
    return _done(b, made)


def grc_g1_m1():
    r = Report("GRC G1 Mission 1: Governance and the three lines")
    _classify(r, g(1) / "lines.csv", {i: v for i, _, v in LINES}, "line", 9, [v for *_, v in LINES])
    return r


def grc_g1_m2():
    r = Report("GRC G1 Mission 2: The language of risk")
    _classify(r, g(1) / "vocabulary.csv", {i: v for i, _, v in VOCAB}, "term", 9, [v for *_, v in VOCAB])
    return r


def grc_g1_m3():
    r = Report("GRC G1 Mission 3: Governance charter (module proof)")
    t = _proof(r, g(1) / "governance-charter.md", ["purpose", "roles", "three lines", "risk appetite", "reporting", "review"])
    r.check(re.search(r"(?i)board|committee", t) and re.search(r"(?i)appetite", t), "Names who decides and states a risk appetite", "who sets risk appetite, and what is it?")
    return r


# ---------- G2 NIST CSF 2.0 ----------
CSF = [("F1", "Set who is accountable for cybersecurity and how it is funded.", "govern"), ("F2", "Keep an inventory of laptops, servers and software.", "identify"),
       ("F3", "Require MFA for all remote access.", "protect"), ("F4", "Alert the SOC when an account logs in from two countries within an hour.", "detect"),
       ("F5", "Isolate an infected laptop and contain the incident.", "respond"), ("F6", "Restore the tracker database from backup after ransomware.", "recover"),
       ("F7", "Assess the cybersecurity of a new cloud supplier before signing.", "govern"), ("F8", "Rate the business risk of each system.", "identify"),
       ("F9", "Train staff to recognise phishing.", "protect"), ("F10", "Review firewall logs daily for unusual traffic.", "detect"),
       ("F11", "Tell customers and the regulator about a breach.", "respond"), ("F12", "Hold a lessons-learned review and update the recovery plan.", "recover"),
       ("F13", "Encrypt laptops' disks.", "protect"), ("F14", "Find and record vulnerabilities in systems.", "identify"),
       ("F15", "Approve the organisation's cybersecurity strategy and policy.", "govern"), ("F16", "Analyse an alert to decide whether it is an incident.", "respond")]
# category, current maturity level (0-4), target level (0-4), importance (1-3)
PROFILE = [("GV.RM Risk management strategy", 2, 3, 3), ("GV.SC Supply chain risk", 0, 2, 2), ("ID.AM Asset management", 2, 3, 2),
           ("ID.RA Risk assessment", 2, 3, 3), ("PR.AA Identity and access", 1, 4, 3), ("PR.AT Awareness and training", 1, 2, 2),
           ("PR.DS Data security", 2, 3, 3), ("PR.PS Platform security", 2, 3, 2), ("DE.CM Continuous monitoring", 0, 3, 3),
           ("RS.MA Incident management", 2, 3, 3), ("RC.RP Recovery plan execution", 1, 3, 3), ("GV.PO Policy", 2, 3, 1)]


def csf_priorities():
    sc = sorted(PROFILE, key=lambda p: (-(p[2] - p[1]) * p[3], p[0]))
    return [p[0].split()[0] for p in sc[:3]]


def seed_g2():
    made, b = [], g(2)
    _seed_items(b, "activities.csv", CSF, made)
    _put(b / "profile.csv", _csv(["category", "current_level", "target_level", "importance"], PROFILE), made)
    return _done(b, made)


def grc_g2_m1():
    r = Report("GRC G2 Mission 1: The six CSF functions")
    _classify(r, g(2) / "functions.csv", {i: v for i, _, v in CSF}, "function", 14, [v for *_, v in CSF])
    return r


def grc_g2_m2():
    r = Report("GRC G2 Mission 2: Current and target profiles")
    rows = _rows(r, g(2) / "gaps.csv", "write GRC/G2/gaps.csv (category,gap,priority_score)")
    got = {x.get("category", "").split()[0].upper(): x for x in rows}
    ok = sum(str(got.get(c.split()[0].upper(), {}).get("gap", "")).strip() == str(t - cu) and str(got.get(c.split()[0].upper(), {}).get("priority_score", "")).strip() == str((t - cu) * i)
             for c, cu, t, i in PROFILE)
    r.check(ok >= 11, f"Gaps and priority scores right: {ok}/12", "gap = target - current; priority_score = gap x importance")
    top = [x.strip().upper() for x in re.split(r"[,;\s]+", _txt(g(2) / "top3.txt")) if x.strip()]
    r.check(sorted(top[:3]) == sorted(csf_priorities()), "Top three priorities right", "the three highest priority scores")
    return r


def grc_g2_m3():
    r = Report("GRC G2 Mission 3: CSF profile report (module proof)")
    t = _proof(r, g(2) / "csf-profile.md", ["summary", "scope", "current profile", "target profile", "gaps and priorities", "roadmap"])
    r.check(all(p.lower() in t.lower() for p in csf_priorities()), "Report names the three priority categories", "use the category codes, e.g. PR.AA")
    return r


# ---------- G3 ISO/IEC 27001 concepts ----------
CLAUSES = [("C1", "List interested parties such as customers, regulators and staff, and what they expect.", "4"),
           ("C2", "Top management approves the information security policy and gives resources.", "5"),
           ("C3", "Assess information security risks and choose treatments.", "6"),
           ("C4", "Make sure staff are competent and aware of the policy.", "7"),
           ("C5", "Carry out the risk treatment plan and control changes.", "8"),
           ("C6", "Run internal audits and a management review.", "9"),
           ("C7", "Fix nonconformities found in audit and remove their causes.", "10"),
           ("C8", "Define the ISMS scope: which offices, systems and services.", "4"),
           ("C9", "Set measurable information security objectives.", "6"),
           ("C10", "Control documented information: versions, approval, access.", "7")]
THEMES = [("A1", "Rules for acceptable use of information and equipment", "organizational"), ("A2", "Background checks before hiring", "people"),
          ("A3", "Locks and visitor sign-in at office entrances", "physical"), ("A4", "Malware protection on endpoints", "technological"),
          ("A5", "Security requirements in supplier agreements", "organizational"), ("A6", "Security awareness training", "people"),
          ("A7", "Protecting cabling from damage and interception", "physical"), ("A8", "Logging and monitoring of systems", "technological"),
          ("A9", "Incident management planning", "organizational"), ("A10", "Disciplinary process for policy breaches", "people"),
          ("A11", "Secure disposal of equipment holding data", "physical"), ("A12", "Backup of information", "technological"),
          ("A13", "Threat intelligence", "organizational"), ("A14", "Remote working arrangements", "people"),
          ("A15", "Secure authentication", "technological"), ("A16", "Clear desk and clear screen", "physical")]


def seed_g3():
    made, b = [], g(3)
    _seed_items(b, "activities.csv", CLAUSES, made)
    _seed_items(b, "controls.csv", THEMES, made)
    return _done(b, made)


def grc_g3_m1():
    r = Report("GRC G3 Mission 1: The management system clauses")
    _classify(r, g(3) / "clauses.csv", {i: v for i, _, v in CLAUSES}, "clause", 9, [v for *_, v in CLAUSES])
    return r


def grc_g3_m2():
    r = Report("GRC G3 Mission 2: Control themes")
    _classify(r, g(3) / "themes.csv", {i: v for i, _, v in THEMES}, "theme", 14, [v for *_, v in THEMES])
    return r


def grc_g3_m3():
    r = Report("GRC G3 Mission 3: Scope and Statement of Applicability (module proof)")
    rows = _rows(r, g(3) / "soa.csv", "write GRC/G3/soa.csv (control,applicable,justification,status)")
    good = [x for x in rows if _norm(x.get("applicable")) in ("yes", "no") and len(x.get("justification", "")) >= 20
            and _norm(x.get("status")) in ("implemented", "partial", "planned", "not_applicable")]
    r.check(len(good) >= 12, f"12+ complete SoA rows ({len(good)})", "applicable yes/no, a real justification, status implemented/partial/planned/not_applicable")
    r.check(any(_norm(x.get("applicable")) == "no" for x in good), "At least one control justified as not applicable", "explain why a control does not apply")
    _proof(r, g(3) / "isms-scope.md", ["scope", "interested parties", "boundaries", "exclusions"], 200)
    return r


# ---------- G4 risk assessment ----------
RISKS = [("R1", "Ransomware on the tracker server", 4, 5), ("R2", "Driver sells customer addresses", 2, 4), ("R3", "Depot flood in rainy season", 3, 3),
         ("R4", "Laptop stolen from a car", 3, 2), ("R5", "Payroll fraud by a finance clerk", 2, 5), ("R6", "Website defaced", 2, 2),
         ("R7", "Internet outage over a day", 4, 3), ("R8", "Phishing steals email passwords", 5, 4), ("R9", "Printer leaks old print jobs", 1, 2),
         ("R10", "Key supplier goes out of business", 2, 4)]


def rating(s):
    return "low" if s <= 4 else "medium" if s <= 9 else "high" if s <= 16 else "critical"


TREAT = [("T1", "Risk score 6; appetite allows medium risks in operations; fixing costs more than the expected loss.", "accept"),
         ("T2", "Cargo theft risk; insurer offers cover at a fair premium; KFL cannot prevent all road theft.", "transfer"),
         ("T3", "Plan to store customers' ID card scans that the business does not need; high privacy risk.", "avoid"),
         ("T4", "Phishing risk score 20; MFA and training would cut it sharply at low cost.", "mitigate"),
         ("T5", "Old unsupported accounting app used by one clerk; a supported module is already licensed.", "avoid"),
         ("T6", "Server room fire risk; extinguishers and an off-site backup reduce it.", "mitigate"),
         ("T7", "Minor risk of a meeting room projector failing; score 2.", "accept"),
         ("T8", "Contractual risk of late-delivery penalties; a courier partner contract shifts liability to them.", "transfer")]


def seed_g4():
    made, b = [], g(4)
    _put(b / "risks.csv", _csv(["id", "risk", "likelihood", "impact"], RISKS), made)
    _seed_items(b, "treatment-cases.csv", TREAT, made)
    return _done(b, made)


def grc_g4_m1():
    r = Report("GRC G4 Mission 1: Scoring risk")
    rows = _rows(r, g(4) / "scored.csv", "write GRC/G4/scored.csv (id,score,rating)")
    got = {x.get("id", "").upper(): x for x in rows}
    ok = sum(str(got.get(i, {}).get("score", "")).strip() == str(l * m) and _norm(got.get(i, {}).get("rating")) == rating(l * m) for i, _, l, m in RISKS)
    r.check(ok == 10, f"Scores and ratings right: {ok}/10", "score = likelihood x impact; 1-4 low, 5-9 medium, 10-16 high, 20-25 critical")
    t = _txt(g(4) / "heat-map.md")
    r.check(t.count("|") >= 30, "Heat map drawn as a 5 x 5 table", "a markdown table: impact across, likelihood down, risk IDs in cells")
    return r


def grc_g4_m2():
    r = Report("GRC G4 Mission 2: Treating risk")
    _classify(r, g(4) / "treatments.csv", {i: v for i, _, v in TREAT}, "treatment", 7, [v for *_, v in TREAT])
    return r


REG_COLS = ["id", "risk", "owner", "likelihood", "impact", "inherent_score", "treatment", "controls", "residual_likelihood", "residual_impact", "residual_score"]


def _register(r, path, n):
    rows = _rows(r, path, f"write {path.name} with columns " + ",".join(REG_COLS))
    def num(v):
        try:
            return int(str(v).strip())
        except ValueError:
            return None
    good = 0
    for x in rows:
        li, im, rl, ri = (num(x.get(k)) for k in ("likelihood", "impact", "residual_likelihood", "residual_impact"))
        if None in (li, im, rl, ri):
            continue
        good += (num(x.get("inherent_score")) == li * im and num(x.get("residual_score")) == rl * ri and rl * ri <= li * im
                 and _norm(x.get("treatment")) in ("mitigate", "accept", "transfer", "avoid") and len(x.get("owner", "")) >= 3 and len(x.get("controls", "")) >= 10)
    r.check(good >= n, f"{good} complete, consistent risks (need {n})", "scores = likelihood x impact; residual not above inherent; owner, treatment and controls filled")
    return rows


def grc_g4_m3():
    r = Report("GRC G4 Mission 3: The KFL risk register (module proof)")
    _register(r, g(4) / "risk-register.csv", 10)
    return r


# ---------- G5 policies and controls ----------
DOCS = [("D1", "All access to KFL systems must be approved by the information owner.", "policy"),
        ("D2", "Passwords must be at least 12 characters and MFA is required for email and VPN.", "standard"),
        ("D3", "Step 1: open the access request in the portal. Step 2: check manager approval. Step 3: add the user to the group.", "procedure"),
        ("D4", "Staff may find it helpful to use a password manager such as KeePassXC.", "guideline"),
        ("D5", "KFL protects personal data in line with applicable laws.", "policy"),
        ("D6", "Laptops must use full-disk encryption with AES-256 and recovery keys stored in device management.", "standard"),
        ("D7", "To restore a file: open the backup console, choose the date, select the file, restore to a new folder, check the hash.", "procedure"),
        ("D8", "Consider locking your screen when you leave your desk, even for a moment.", "guideline")]
CONTROLS = [("K1", "Door access cards for the server room", "preventive", "physical"), ("K2", "Monthly review of firewall logs", "detective", "technical"),
            ("K3", "Restoring systems from backup after an incident", "corrective", "technical"), ("K4", "Background checks before hiring drivers", "preventive", "administrative"),
            ("K5", "CCTV recording in the warehouse", "detective", "physical"), ("K6", "Antivirus quarantining a malicious file", "corrective", "technical"),
            ("K7", "Security awareness training", "preventive", "administrative"), ("K8", "Quarterly access review", "detective", "administrative"),
            ("K9", "Multi-factor authentication", "preventive", "technical"), ("K10", "Fire suppression in the server room", "corrective", "physical"),
            ("K11", "Disciplinary action after a policy breach", "corrective", "administrative"), ("K12", "Intrusion detection alerts", "detective", "technical")]
POLICIES = {"access-control-policy.md": "Access control", "acceptable-use-policy.md": "Acceptable use", "backup-policy.md": "Backup"}
POLICY_HEADS = ["purpose", "scope", "policy statements", "roles", "exceptions", "review"]


def seed_g5():
    made, b = [], g(5)
    _seed_items(b, "documents.csv", DOCS, made)
    _put(b / "controls.csv", _csv(["id", "control"], [(i, t) for i, t, *_ in CONTROLS]), made)
    return _done(b, made)


def grc_g5_m1():
    r = Report("GRC G5 Mission 1: Policies, standards, procedures and guidelines")
    _classify(r, g(5) / "document-types.csv", {i: v for i, _, v in DOCS}, "type", 7, [v for *_, v in DOCS])
    return r


def grc_g5_m2():
    r = Report("GRC G5 Mission 2: Control types")
    rows = _rows(r, g(5) / "control-types.csv", "write GRC/G5/control-types.csv (id,function,category)")
    got = {x.get("id", "").upper(): x for x in rows}
    ok = sum(_norm(got.get(i, {}).get("function")) == f and _norm(got.get(i, {}).get("category")) == c for i, _, f, c in CONTROLS)
    r.check(ok >= 10, f"Function and category right: {ok}/12 (need 10)", "function: preventive, detective, corrective; category: administrative, technical, physical")
    return r


def _policy_ok(t):
    hs = _heads(t)
    return all(any(h.startswith(n) for h in hs) for n in POLICY_HEADS) and len(t.split()) >= 250 and re.search(r"(?im)^version:\s*\S", t) and re.search(r"(?im)^owner:\s*\S", t)


def grc_g5_m3():
    r = Report("GRC G5 Mission 3: The KFL policy set (module proof)")
    for f, name in POLICIES.items():
        r.check(_policy_ok(_txt(g(5) / f)), f"{name} policy complete ({f})", "sections " + ", ".join(POLICY_HEADS) + "; 'Version:' and 'Owner:' lines; 250+ words")
    return r


# ---------- G6 audit and evidence ----------
EVID = [("E1", "MFA enforced for email", "Screenshot of the email admin console showing the MFA policy applied to all users, dated this month", "yes"),
        ("E2", "Backups tested monthly", "The IT manager says restores are tested", "no"),
        ("E3", "Leavers disabled within 1 day", "HR leaver list for the quarter matched to account disable dates from the directory", "yes"),
        ("E4", "Security training completed by all staff", "Training slides", "no"),
        ("E5", "Firewall rules reviewed quarterly", "Signed review records for all four quarters with changes listed", "yes"),
        ("E6", "Laptops encrypted", "Device management export showing encryption status of all 64 laptops", "yes"),
        ("E7", "Visitor log at reception", "Photo of an empty visitor book", "no"),
        ("E8", "Access reviews done quarterly", "Email from 2025 saying 'review done'", "no")]


def requests():
    rng = random.Random(606)
    rows = []
    for i in range(1, 61):
        day = rng.randint(1, 27)
        approved = "" if i in (9, 41) else f"2027-02-{max(1, day - (2 if i in (23, 52) else 0)) + (3 if i in (23, 52) else 0):02d}"
        rows.append([f"AR{i:03d}", f"2027-02-{day:02d}", rng.choice(["Finance-RW", "Ops-RW", "HR-RW", "VPN"]), approved])
    return rows


SAMPLE = ["AR003", "AR009", "AR012", "AR017", "AR023", "AR028", "AR031", "AR036", "AR041", "AR044", "AR047", "AR050", "AR052", "AR055", "AR059"]


def exceptions():
    out = {}
    for rid, granted, _, appr in requests():
        if rid in SAMPLE:
            out[rid] = "no_approval" if not appr else "approved_after_grant" if appr > granted else "ok"
    return out


def seed_g6():
    made, b = [], g(6)
    _put(b / "evidence.csv", _csv(["id", "control", "evidence"], [(i, c, e) for i, c, e, _ in EVID]), made)
    _put(b / "access-requests.csv", _csv(["id", "granted", "group", "approved"], requests()), made)
    _put(b / "sample.txt", "\n".join(SAMPLE) + "\n", made)
    return _done(b, made)


def grc_g6_m1():
    r = Report("GRC G6 Mission 1: Is the evidence enough?")
    _classify(r, g(6) / "evidence-review.csv", {i: v for i, *_, v in EVID}, "sufficient", 7, ["yes", "no"])
    return r


def grc_g6_m2():
    r = Report("GRC G6 Mission 2: Sampling and testing a control")
    _classify(r, g(6) / "test-results.csv", exceptions(), "result", 15, ["ok", "no_approval", "approved_after_grant"])
    return r


def grc_g6_m3():
    r = Report("GRC G6 Mission 3: Audit findings (module proof)")
    t = _txt(g(6) / "audit-findings.md")
    blocks = [m.group(1) for m in re.finditer(r"(?ms)^##\s+.*?$\n(.*?)(?=^##\s|\Z)", t)]
    good = sum(all(re.search(rf"(?im)^\s*[-*]?\s*\**{k}\**\s*:\s*\S", x) for k in ("condition", "criteria", "cause", "effect", "recommendation")) for x in blocks)
    r.check(good >= 2, f"Two or more findings with Condition, Criteria, Cause, Effect, Recommendation ({good})", "one ## heading per finding")
    bad = [k for k, v in exceptions().items() if v != "ok"]
    r.check(all(x in t for x in bad), "Findings cite the exception request IDs", "list the failed sample items")
    r.check(re.search(r"(?im)^\s*[-*]?\s*\**rating\**\s*:\s*(high|medium|low)", t), "Findings are rated", "Rating: high, medium or low")
    return r


# ---------- G7 privacy ----------
BASES = [("B1", "Paying staff salaries and keeping their bank details.", "contract"), ("B2", "Sending staff tax deductions to the revenue authority.", "legal_obligation"),
         ("B3", "A monthly marketing newsletter to people who signed up on the website.", "consent"),
         ("B4", "CCTV in the warehouse to prevent theft, with signs and limited retention.", "legitimate_interests"),
         ("B5", "Telling paramedics a driver's blood group after a crash when he is unconscious.", "vital_interests"),
         ("B6", "Delivering a parcel to the address the customer gave when ordering.", "contract"),
         ("B7", "A government health agency running a vaccination register under its statutory duties.", "public_task"),
         ("B8", "Keeping invoices for the period tax law requires.", "legal_obligation")]
PRINCIPLES = [("P1", "Collecting customers' dates of birth 'just in case' for a parcel service.", "data_minimisation"),
              ("P2", "Keeping CVs of rejected applicants forever.", "storage_limitation"),
              ("P3", "Using delivery addresses to sell lists to advertisers.", "purpose_limitation"),
              ("P4", "Customer phone numbers never updated, so texts reach strangers.", "accuracy"),
              ("P5", "Customer list emailed unencrypted to a personal Gmail.", "integrity_and_confidentiality"),
              ("P6", "No privacy notice telling customers what KFL does with their data.", "transparency"),
              ("P7", "No records showing how KFL complies.", "accountability")]
BREACH = [("X1", "Laptop with 4,000 customer records stolen; disk encrypted, key safe.", "no"),
          ("X2", "Spreadsheet of 900 staff salaries and bank details emailed to the wrong external company.", "yes"),
          ("X3", "Ransomware encrypted the customer database; no backup copy left; data may have been copied out.", "yes"),
          ("X4", "A colleague briefly saw a customer's address on a screen in the office.", "no"),
          ("X5", "Public website bug showed other customers' names and phone numbers to logged-in users for two days.", "yes"),
          ("X6", "Paper delivery note with one customer's name found in the depot bin.", "no")]


def seed_g7():
    made, b = [], g(7)
    _seed_items(b, "processing.csv", BASES, made)
    _seed_items(b, "principle-cases.csv", PRINCIPLES, made)
    _seed_items(b, "breaches.csv", BREACH, made)
    return _done(b, made)


def grc_g7_m1():
    r = Report("GRC G7 Mission 1: Principles and lawful bases")
    _classify(r, g(7) / "lawful-bases.csv", {i: v for i, _, v in BASES}, "basis", 7, [v for *_, v in BASES])
    _classify(r, g(7) / "principles.csv", {i: v for i, _, v in PRINCIPLES}, "principle", 6, [v for *_, v in PRINCIPLES])
    return r


def grc_g7_m2():
    r = Report("GRC G7 Mission 2: Breaches and rights")
    _classify(r, g(7) / "breach-decisions.csv", {i: v for i, _, v in BREACH}, "notify_regulator", 6, ["yes", "no"])
    t = _txt(g(7) / "breach-notice.md")
    r.check(re.search(r"(?i)72 hours", t) and all(re.search(rf"(?i){k}", t) for k in ("what happened", "data", "contact", "steps")),
            "Regulator notice draft for X2 covers what happened, data, steps, contact and the 72-hour clock", "write GRC/G7/breach-notice.md")
    return r


ROPA_COLS = ["activity", "purpose", "lawful_basis", "data_categories", "data_subjects", "recipients", "retention", "security"]


def grc_g7_m3():
    r = Report("GRC G7 Mission 3: Records of processing and a DPIA (module proof)")
    rows = _rows(r, g(7) / "ropa.csv", "write GRC/G7/ropa.csv with columns " + ",".join(ROPA_COLS))
    good = sum(all(len(x.get(c, "")) >= 3 for c in ROPA_COLS) and _norm(x.get("lawful_basis")) in
               {"consent", "contract", "legal_obligation", "vital_interests", "public_task", "legitimate_interests"} for x in rows)
    r.check(good >= 6, f"Six or more complete processing records ({good})", "every column filled; lawful_basis from the six bases")
    _proof(r, g(7) / "dpia.md", ["description", "necessity", "risks to people", "measures", "residual risk", "decision"], 350)
    return r


# ---------- G8 third-party risk ----------
VENDORS = [("S1", "Cloud host for the tracker system; holds all customer data; outage stops deliveries.", "critical"),
           ("S2", "Payroll provider; holds staff bank and salary data.", "high"),
           ("S3", "Office cleaning company; no system access; escorted in server room.", "low"),
           ("S4", "Marketing agency; receives newsletter subscriber emails.", "medium"),
           ("S5", "Mobile money gateway processing all customer payments.", "critical"),
           ("S6", "Stationery supplier; no data, no access.", "low"),
           ("S7", "IT support contractor with admin access to office PCs.", "high"),
           ("S8", "Translation service for public notices; no personal data.", "low")]
REVIEW = [("Q1", "Do you encrypt customer data at rest? Answer: Yes. Evidence: none provided.", "missing_evidence"),
          ("Q2", "Independent security report? Answer: SOC 2 Type II report dated 2024-03 (period ended 2023-12).", "outdated_evidence"),
          ("Q3", "Breach notification to customers? Answer: Within 30 days.", "weak_commitment"),
          ("Q4", "MFA for admin access? Answer: Yes; screenshot of policy applied to all admins provided.", "ok"),
          ("Q5", "Subprocessors? Answer: We use several partners; list available on request.", "missing_evidence"),
          ("Q6", "Data location? Answer: Data stored in the EU and South Africa, listed in the DPA annex.", "ok")]


def seed_g8():
    made, b = [], g(8)
    _seed_items(b, "vendors.csv", VENDORS, made)
    _seed_items(b, "questionnaire.csv", REVIEW, made)
    return _done(b, made)


def grc_g8_m1():
    r = Report("GRC G8 Mission 1: Tiering suppliers")
    _classify(r, g(8) / "tiers.csv", {i: v for i, _, v in VENDORS}, "tier", 7, [v for *_, v in VENDORS])
    return r


def grc_g8_m2():
    r = Report("GRC G8 Mission 2: Reviewing a security questionnaire")
    _classify(r, g(8) / "questionnaire-review.csv", {i: v for i, _, v in REVIEW}, "finding", 5, [v for *_, v in REVIEW])
    return r


def grc_g8_m3():
    r = Report("GRC G8 Mission 3: Vendor risk assessment (module proof)")
    t = _proof(r, g(8) / "vendor-assessment.md", ["supplier", "tier", "findings", "contract requirements", "decision", "monitoring"])
    r.check(re.search(r"(?i)(approve|reject|conditional)", t), "States a decision: approve, conditional or reject", "be clear")
    return r


# ---------- G9 AI governance ----------
AIUSE = [("U1", "A CV-screening tool that ranks job applicants for KFL vacancies.", "high"),
         ("U2", "A customer service chatbot on the KFL website.", "limited"),
         ("U3", "A spam filter for staff email.", "minimal"),
         ("U4", "A system that scores citizens' social behaviour to decide access to services.", "prohibited"),
         ("U5", "AI that decides whether customers get credit for pay-later deliveries.", "high"),
         ("U6", "AI route optimisation for delivery vans.", "minimal"),
         ("U7", "AI-generated video of the CEO used in a public advert.", "limited"),
         ("U8", "A tool exploiting children's vulnerabilities to push purchases.", "prohibited")]
RMF = [("M1", "Set roles, accountability and policy for AI use.", "govern"), ("M2", "Describe the AI system's context, users and possible harms.", "map"),
       ("M3", "Test the model's accuracy and bias on local data.", "measure"), ("M4", "Decide on and apply controls, then monitor incidents.", "manage"),
       ("M5", "Keep an inventory of AI systems in use.", "govern"), ("M6", "Track error rates by region after go-live.", "measure"),
       ("M7", "Identify who could be affected by wrong decisions.", "map"), ("M8", "Withdraw a model that harms users and record why.", "manage")]


def seed_g9():
    made, b = [], g(9)
    _seed_items(b, "ai-uses.csv", AIUSE, made)
    _seed_items(b, "rmf-activities.csv", RMF, made)
    return _done(b, made)


def grc_g9_m1():
    r = Report("GRC G9 Mission 1: AI risk tiers")
    _classify(r, g(9) / "ai-tiers.csv", {i: v for i, _, v in AIUSE}, "tier", 7, [v for *_, v in AIUSE])
    return r


def grc_g9_m2():
    r = Report("GRC G9 Mission 2: Managing AI risk")
    _classify(r, g(9) / "rmf.csv", {i: v for i, _, v in RMF}, "function", 7, [v for *_, v in RMF])
    return r


def grc_g9_m3():
    r = Report("GRC G9 Mission 3: KFL AI use policy (module proof)")
    t = _proof(r, g(9) / "ai-policy.md", ["purpose", "scope", "allowed uses", "prohibited uses", "data rules", "human oversight", "inventory and review"])
    r.check(re.search(r"(?i)personal data|confidential", t) and re.search(r"(?i)human", t), "Covers data rules and human oversight", "say what data must never go into AI tools and who checks outputs")
    return r


# ---------- Capstone ----------
def seed_cap():
    made, b = [], cap()
    _put(b / "brief.md", """# Capstone brief: KFL Group GRC programme

KFL Group's board asked for a first GRC baseline before opening a new office in Kigali.
Deliver:
1. risk-register.csv: 15+ risks across the group (same columns as G4).
2. policies/: an information security policy and two topic policies of your choice (G5 structure).
3. audit-report.md: an internal audit of one control area you choose, with sample testing and findings (G6 structure).
4. board-briefing.md: a two-page briefing for the board.
Use KFL's offices (Freetown, Accra, Lagos, Nairobi) and the laws that apply to each.
""", made)
    return _done(b, made)


def grc_cap_m1():
    r = Report("GRC Capstone Mission 1: Risk register, policies and audit")
    _register(r, cap() / "risk-register.csv", 15)
    pols = sorted((cap() / "policies").glob("*.md")) if (cap() / "policies").is_dir() else []
    ok = sum(bool(_policy_ok(_txt(p))) for p in pols)
    r.check(ok >= 3, f"Three or more complete policies in GRC/CAP/policies/ ({ok})", "G5 structure, Version and Owner lines")
    _proof(r, cap() / "audit-report.md", ["objective", "scope", "method", "sample", "findings", "conclusion"], 500)
    return r


def grc_cap_m2():
    r = Report("GRC Capstone Mission 2: Board briefing")
    t = _proof(r, cap() / "board-briefing.md", ["summary", "top risks", "compliance", "decisions needed"], 400)
    r.check(re.search(r"(?i)appetite", t) and re.search(r"(?i)(budget|cost|Le |\$|€)", t), "Mentions risk appetite and cost", "boards decide on appetite and money")
    return r


SEEDS = {f"grc-g{i}": globals()[f"seed_g{i}"] for i in range(1, 10)}
SEEDS["grc-cap"] = seed_cap
CHECKS = {f"grc-g{i}-m{m}": globals()[f"grc_g{i}_m{m}"] for i in range(1, 10) for m in (1, 2, 3)}
CHECKS.update({"grc-cap-m1": grc_cap_m1, "grc-cap-m2": grc_cap_m2})
