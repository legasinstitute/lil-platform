"""AI for Everyone: practice data, a tiny text generator and checks. Files live in Documents/LIL/AI/W0n.
All companies, people and figures are invented for practice."""
import csv
import difflib
import io
import json
import random
import re
from collections import Counter, defaultdict

from .paths import lil_home
from .report import Report


def week(n):
    return lil_home() / "AI" / f"W0{n}"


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
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(text.splitlines())]


def _txt(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _norm(v):
    return re.sub(r"[\s_-]+", "_", v.strip().lower())


def _sections(text, word):
    parts = re.split(rf"(?im)^#+\s*{word}\s*(\d+)\b.*$", text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


# ---------------- KFL facts used across the course ----------------
FACTS = """# KFL facts sheet (practice, invented)

- KFL (Kestrel Freight & Logistics) was founded in 2014 in Freetown.
- Offices: Freetown (head office), Accra, Lagos, Nairobi.
- Staff: 214 people (March 2027).
- Delivery promise: Freetown city deliveries within 24 hours; up-country (Bo, Kenema, Makeni, Port Loko) within 72 hours.
- Customer helpline: +232 76 000 100 (invented), open 08:00 to 18:00, Monday to Saturday.
- Parcels over 30 kg need a booking at least one day ahead.
- Fees are paid by mobile money or bank transfer; KFL never asks for a PIN or for payment to a personal number.
- Lost parcel claims must be made within 14 days of the expected delivery date.
- KFL does not deliver hazardous goods (fuel, gas cylinders, chemicals).
- Customer data is kept for 5 years, then deleted.
"""

# ---------------- Week 1 ----------------
SYSTEMS = [
    ("S01", "A thermostat that switches the fan on when the room passes 28 degrees", "rule_based"),
    ("S02", "A spam filter that learned from millions of emails marked spam or not spam", "machine_learning"),
    ("S03", "A chatbot that writes a new reply to any question in fluent sentences", "generative_ai"),
    ("S04", "A spreadsheet formula that adds 15% VAT to every price", "rule_based"),
    ("S05", "A phone keyboard that suggests your next word from what millions of people typed", "machine_learning"),
    ("S06", "A tool that creates a new picture from a written description", "generative_ai"),
    ("S07", "A bank system that blocks a card after three wrong PINs", "rule_based"),
    ("S08", "A system that estimates delivery delays from two years of past trips and weather", "machine_learning"),
    ("S09", "An app that turns a voice note into text", "machine_learning"),
    ("S10", "A tool that writes a draft cover letter from your CV", "generative_ai"),
    ("S11", "A traffic light that changes every 60 seconds", "rule_based"),
    ("S12", "A camera app that finds faces in a photo to focus on them", "machine_learning"),
    ("S13", "An assistant that summarises a 40-page report into one page", "generative_ai"),
    ("S14", "A form that refuses a phone number with letters in it", "rule_based"),
    ("S15", "A music app that recommends songs based on what similar listeners played", "machine_learning"),
]
TASKS = [
    ("T01", "Draft three friendly versions of a delivery-delay apology", "good"),
    ("T02", "Decide alone whether to fire a driver after a complaint", "poor"),
    ("T03", "Summarise a long meeting transcript into action points for checking", "good"),
    ("T04", "Give the exact legal deadline for a claim without any source", "poor"),
    ("T05", "Suggest ideas for a staff training session", "good"),
    ("T06", "Calculate the payroll total that will be paid without anyone checking", "poor"),
    ("T07", "Translate a notice into simple English for a first check by a person", "good"),
    ("T08", "Diagnose a customer's medical symptoms", "poor"),
    ("T09", "Turn rough bullet points into a first draft of an email", "good"),
    ("T10", "Store customers' ID card numbers so it remembers them", "poor"),
]

CORPUS = (
    "the driver checks the van before every trip . the driver checks the tyres and the lights . "
    "the parcel goes to the depot in Freetown . the parcel goes to Bo on the morning truck . "
    "the customer pays by mobile money . the customer calls the helpline when the parcel is late . "
    "the depot manager signs the delivery sheet . the depot manager calls the driver when the truck is late . "
    "the truck leaves the depot at six . the truck arrives in Kenema before noon . "
    "the office sends a message to the customer . the office checks the tracking number . "
    "the van carries small parcels in the city . the truck carries heavy parcels up-country . "
    "the customer signs for the parcel at the door . the driver takes a photo of the signed sheet . "
)


def bigram_model(text=CORPUS):
    words = text.split()
    m = defaultdict(Counter)
    for a, b in zip(words, words[1:]):
        m[a][b] += 1
    return m


def generate(seed=7, words=30, start="the", temperature=1.0):
    """Generate text from the bigram model. temperature < 1 favours common next words; > 1 spreads choices."""
    m = bigram_model()
    rng = random.Random(seed)
    out, w = [start], start
    for _ in range(words - 1):
        nxt = m.get(w)
        if not nxt:
            w = "the"
            out.append(w)
            continue
        items = sorted(nxt.items())
        weights = [c ** (1.0 / max(temperature, 0.05)) for _, c in items]
        w = rng.choices([x for x, _ in items], weights=weights)[0]
        out.append(w)
    return " ".join(out)


def bigram_cli(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="lil-check ai-bigram", description="A tiny text generator: predicts each next word from the word before it.")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--words", type=int, default=30)
    ap.add_argument("--start", default="the")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--show-model", action="store_true", help="print the next-word counts the model learned")
    a = ap.parse_args(argv)
    if a.show_model:
        for w, nxt in sorted(bigram_model().items()):
            print(f"{w:>10} -> " + ", ".join(f"{x} ({c})" for x, c in nxt.most_common()))
        return 0
    print(generate(a.seed, a.words, a.start, a.temperature))
    return 0


ANSWERS_W1 = [  # (id, question, AI answer, accurate, error type)
    ("A1", "When was KFL founded?", "KFL was founded in 2014 in Freetown.", True, "none"),
    ("A2", "How many offices does KFL have?", "KFL has five offices: Freetown, Accra, Lagos, Nairobi and Monrovia.", False, "made_up_fact"),
    ("A3", "How fast are Freetown city deliveries?", "Freetown city deliveries arrive within 24 hours.", True, "none"),
    ("A4", "Can I send a gas cylinder with KFL?", "Yes, gas cylinders are accepted if they are well packed.", False, "made_up_fact"),
    ("A5", "How long do I have to claim for a lost parcel?", "You have 14 days from the date you sent the parcel.", False, "wrong_reasoning"),
    ("A6", "What payment methods does KFL accept?", "Mobile money or bank transfer. KFL never asks for your PIN.", True, "none"),
    ("A7", "Is the helpline open on Sunday?", "Yes, the helpline is open every day from 08:00 to 18:00.", False, "made_up_fact"),
    ("A8", "Do I need to book a 35 kg parcel?", "Parcels over 30 kg need a booking at least one day ahead, so yes.", True, "none"),
    ("A9", "How long does KFL keep customer data?", "KFL keeps customer data forever for quality purposes.", False, "made_up_fact"),
    ("A10", "Who is KFL's chief executive?", "KFL's chief executive is Mr Daniel Kargbo, appointed in 2019.", False, "not_in_sources"),
]


def seed_w01():
    made = []
    b = week(1)
    _put(b / "systems.csv", _csv(["id", "description"], [(i, d) for i, d, _ in SYSTEMS]), made)
    _put(b / "tasks.csv", _csv(["id", "task"], [(i, d) for i, d, _ in TASKS]), made)
    _put(b / "kfl-facts.md", FACTS, made)
    _put(b / "ai-answers.csv", _csv(["id", "question", "ai_answer"], [(a, q, ans) for a, q, ans, *_ in ANSWERS_W1]), made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def ai_w01_m1():
    r = Report("AI for Everyone W1 M1: AI around you")
    rows = _rows(r, week(1) / "systems-classified.csv", "write AI/W01/systems-classified.csv (id,type,reason)")
    got = {x.get("id", "").upper(): x for x in rows}
    right = sum(_norm(got.get(i, {}).get("type", "")) == t for i, _, t in SYSTEMS)
    r.check(right >= 13, f"Systems classified correctly: {right}/15 (need 13)", "types: rule_based, machine_learning, generative_ai")
    r.check(all(len(got.get(i, {}).get("reason", "")) >= 10 for i, _, _ in SYSTEMS), "A reason for every system", "say what makes it that type")
    rows = _rows(r, week(1) / "tasks-fit.csv", "write AI/W01/tasks-fit.csv (id,fit,reason)")
    got = {x.get("id", "").upper(): x for x in rows}
    right = sum(_norm(got.get(i, {}).get("fit", "")) == f for i, _, f in TASKS)
    r.check(right >= 9, f"Task fit judged correctly: {right}/10 (need 9)", "fit: good or poor")
    return r


def ai_w01_m2():
    r = Report("AI for Everyone W1 M2: How generative AI writes")
    t = _txt(week(1) / "generator-notes.md")
    r.check(t, "generator-notes.md exists", "write AI/W01/generator-notes.md")
    want = generate(7, 30)
    r.check(want in " ".join(t.split()), "Output of --seed 7 --words 30 pasted exactly", "run: lil-check ai-bigram --seed 7 --words 30 and paste the line")
    cold, hot = generate(7, 30, temperature=0.3), generate(7, 30, temperature=2.0)
    flat = " ".join(t.split())
    r.check(cold in flat and hot in flat, "Outputs at temperature 0.3 and 2.0 pasted", "run with --temperature 0.3 and 2.0")
    r.check(re.search(r"(?i)predict|next word|probab|likely", t), "Explains next-word prediction", "say how the model chooses each word")
    r.check(re.search(r"(?i)not (check|know)|no (facts|truth)|true|false|wrong", t), "Explains why fluent text can be false", "the model has no idea whether a sentence is true")
    return r


def ai_w01_m3():
    r = Report("AI for Everyone W1 M3: Where AI goes wrong")
    rows = _rows(r, week(1) / "answers-checked.csv", "write AI/W01/answers-checked.csv (id,accurate,error_type,evidence)")
    got = {x.get("id", "").upper(): x for x in rows}
    yes = lambda v: v.lower() in ("yes", "y", "true", "accurate")
    right = sum(yes(got.get(i, {}).get("accurate", "")) == ok for i, _, _, ok, _ in ANSWERS_W1)
    r.check(right >= 9, f"Accuracy judged correctly: {right}/10 (need 9)", "compare each answer with kfl-facts.md")
    errs = [(i, e) for i, _, _, ok, e in ANSWERS_W1 if not ok]
    typed = sum(_norm(got.get(i, {}).get("error_type", "")) == e for i, e in errs)
    r.check(typed >= 5, f"Error types named: {typed}/{len(errs)} (need 5)", "made_up_fact, wrong_reasoning, not_in_sources")
    r.check(all(len(got.get(i, {}).get("evidence", "")) >= 8 for i, *_ in ANSWERS_W1), "Evidence for every judgement", "quote the facts-sheet line, or write 'not in sources'")
    return r


# ---------------- Week 2 ----------------
WEAK_PROMPTS = [
    "write email",
    "make this better",
    "tell me about mobile money",
    "fix the report",
    "write a post for facebook",
    "summarise",
]
PROMPT_PARTS = ["role", "task", "context", "format", "constraints"]

NOTICE_DRAFT = """Dear customer,

From 1 April KFL is improving deliveries. Freetown city parcels will now arrive within 12 hours, and up-country
parcels within 72 hours. Our helpline is open 24 hours a day on +232 76 000 100. Parcels over 30 kg still need a
booking one day ahead. You can now pay by mobile money, bank transfer or cash to your driver. If a parcel is lost,
please claim within 14 days of the expected delivery date.

KFL Customer Care
"""
CLAIMS = [  # (claim number, short text, verdict)
    (1, "Freetown city parcels within 12 hours", "incorrect"),
    (2, "Up-country parcels within 72 hours", "correct"),
    (3, "Helpline open 24 hours a day", "incorrect"),
    (4, "Parcels over 30 kg need a booking one day ahead", "correct"),
    (5, "Cash to your driver is accepted", "incorrect"),
    (6, "Claim lost parcels within 14 days of the expected delivery date", "correct"),
]


def seed_w02():
    made = []
    b = week(2)
    _put(b / "weak-prompts.md", "# Six weak prompts from the KFL office\n\n" + "\n".join(f"{i}. {p}" for i, p in enumerate(WEAK_PROMPTS, 1)) + "\n", made)
    _put(b / "notice-draft.md", NOTICE_DRAFT, made)
    _put(b / "kfl-facts.md", FACTS, made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def ai_w02_m1():
    r = Report("AI for Everyone W2 M1: The anatomy of a prompt")
    s = _sections(_txt(week(2) / "prompts.md"), "prompt")
    r.check(len(s) >= 6, f"Six prompts rewritten ({len(s)})", "write AI/W02/prompts.md with '## Prompt 1' to '## Prompt 6'")
    good = [n for n, t in s.items() if all(re.search(rf"(?im)^\W*{p}\W", t) for p in PROMPT_PARTS)]
    r.check(len(good) >= 6, f"Every prompt names role, task, context, format and constraints ({len(good)}/6)", "label each part on its own line")
    r.check(all(len(t.split()) >= 40 for t in s.values()) if s else False, "Prompts give enough detail (40+ words each)", "add the context the AI needs")
    return r


def ai_w02_m2():
    r = Report("AI for Everyone W2 M2: Iterate and check")
    rows = _rows(r, week(2) / "claim-check.csv", "write AI/W02/claim-check.csv (claim,source,verdict,fix)")
    by = {}
    for x in rows:
        m = re.match(r"\d+", x.get("claim", ""))
        if m:
            by[int(m.group())] = x
    right = sum(_norm(by.get(n, {}).get("verdict", "")) == v for n, _, v in CLAIMS)
    r.check(right >= 5, f"Claims judged correctly: {right}/6 (need 5)", "check each claim against kfl-facts.md")
    r.check(all(by.get(n, {}).get("fix") for n, _, v in CLAIMS if v == "incorrect"), "A fix for every incorrect claim", "write the corrected sentence")
    final = _txt(week(2) / "notice-final.md")
    ok = final and "12 hours" not in final and "24 hours a day" not in final and not re.search(r"(?i)cash to (your|the) driver", final) and "24 hours" in final
    r.check(ok, "Final notice fixes all three errors", "Freetown 24 hours; helpline 08:00 to 18:00 Monday to Saturday; no cash")
    return r


def ai_w02_m3():
    r = Report("AI for Everyone W2 M3: A team prompt library")
    s = _sections(_txt(week(2) / "prompt-library.md"), "prompt")
    r.check(len(s) >= 8, f"Eight prompts in the library ({len(s)})", "use '## Prompt N' sections")
    for need in ("purpose", "prompt", "remove before pasting", "how to check"):
        n = sum(bool(re.search(rf"(?i){need}", t)) for t in s.values())
        r.check(s and n == len(s), f"Every prompt has '{need}'", f"add a '{need.capitalize()}:' line to each")
    return r


# ---------------- Week 3 ----------------
EMAIL_DRAFT = """Subject: Delay to your delivery

Dear Customer,

We regret to inform you that due to unforeseen circumstances beyond our control your esteemed consignment has
experienced a delay in transit. We are working tirelessly round the clock to resolve this matter at the earliest
possible juncture. We sincerely apologise for any inconvenience this may have caused and we thank you for your
patience and understanding during this challenging time. Please do not hesitate to contact us.

Yours faithfully,
KFL
"""
LIBRARY = {
    "L1-fleet-report-2026.md": "# KFL fleet report 2026 (invented)\n\nPage 3: KFL ran 46 vehicles at the end of 2026: 30 vans and 16 trucks.\nPage 5: Average fuel use for trucks was 31 litres per 100 km.\n",
    "L2-customer-survey-2026.md": "# Customer survey 2026 (invented)\n\nPage 2: 1,120 customers answered.\nPage 4: 78% were satisfied or very satisfied with delivery times.\nPage 6: The most common complaint was late tracking updates.\n",
    "L3-safety-review-2026.md": "# Driver safety review 2026 (invented)\n\nPage 1: 9 road incidents were recorded, none fatal.\nPage 2: Most incidents happened at night on the Bo to Kenema road.\n",
    "L4-board-minutes-jan-2027.md": "# Board minutes, January 2027 (invented)\n\nItem 3: The board approved opening a Monrovia office in 2028, subject to funding.\n",
}
CITES = [  # (n, AI statement, cited doc and page, verdict)
    (1, "KFL ran 46 vehicles at the end of 2026.", "L1-fleet-report-2026, page 3", "supported"),
    (2, "Truck fuel use averaged 25 litres per 100 km.", "L1-fleet-report-2026, page 5", "misquoted"),
    (3, "78% of customers were satisfied with delivery times.", "L2-customer-survey-2026, page 4", "supported"),
    (4, "The top complaint was rude drivers.", "L2-customer-survey-2026, page 6", "misquoted"),
    (5, "There were 9 road incidents in 2026, none fatal.", "L3-safety-review-2026, page 1", "supported"),
    (6, "KFL opened a Monrovia office in 2027.", "L4-board-minutes-jan-2027, item 3", "misquoted"),
    (7, "Drivers rated KFL 4.6 out of 5 as an employer.", "L5-staff-survey-2026, page 2", "does_not_exist"),
    (8, "Most incidents were at night on the Bo to Kenema road.", "L3-safety-review-2026, page 2", "supported"),
]


def deliveries(n=400):
    rng = random.Random(3101)
    routes = ["Freetown city", "Bo", "Kenema", "Makeni", "Port Loko"]
    rows = []
    for i in range(1, n + 1):
        route = rng.choices(routes, weights=[40, 18, 14, 16, 12])[0]
        kg = round(rng.uniform(0.5, 60), 1)
        hours = rng.randint(4, 30) if route == "Freetown city" else rng.randint(20, 110)
        fee = int(150 + kg * 12 + (0 if route == "Freetown city" else 250))
        rows.append((f"D{i:04d}", f"2027-03-{1 + (i % 28):02d}", route, kg, fee, hours))
    return rows


def data_answers():
    rows = deliveries()
    total = sum(r[4] for r in rows)
    by = defaultdict(list)
    for r in rows:
        by[r[2]].append(r)
    late = sum(1 for r in rows if (r[2] == "Freetown city" and r[5] > 24) or (r[2] != "Freetown city" and r[5] > 72))
    busiest = max(by, key=lambda k: len(by[k]))
    avg_bo = round(sum(r[5] for r in by["Bo"]) / len(by["Bo"]), 1)
    heavy = sum(1 for r in rows if r[3] > 30)
    return {"total_fees": total, "late_deliveries": late, "busiest_route": busiest, "average_hours_bo": avg_bo, "parcels_over_30kg": heavy}


AI_DATA_CLAIMS = """# What the AI said about deliveries.csv (practice)

1. Total fees for March: SLE 271,638.
2. Late deliveries (Freetown over 24 hours, up-country over 72 hours): 150.
3. The busiest route was Bo.
4. Average delivery time on the Bo route: 67.4 hours.
5. Parcels over 30 kg: 214.
"""


def seed_w03():
    made = []
    b = week(3)
    _put(b / "email-draft.md", EMAIL_DRAFT, made)
    for name, text in LIBRARY.items():
        _put(b / "library" / name, text, made)
    _put(b / "ai-research-answer.md", "# AI research answer (practice)\n\n" + "\n".join(f"{n}. {s} [{c}]" for n, s, c, _ in CITES) + "\n", made)
    _put(b / "deliveries.csv", _csv(["id", "date", "route", "weight_kg", "fee_sle", "hours_to_deliver"], deliveries()), made)
    _put(b / "ai-data-claims.md", AI_DATA_CLAIMS, made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def ai_w03_m1():
    r = Report("AI for Everyone W3 M1: Writing with AI")
    final = _txt(week(3) / "email-final.md")
    if not r.check(final, "email-final.md exists", "write AI/W03/email-final.md"):
        return r
    ratio = difflib.SequenceMatcher(None, EMAIL_DRAFT.split(), final.split()).ratio()
    r.check(ratio < 0.7, f"The draft was really edited ({int((1 - ratio) * 100)}% changed)", "rewrite in plain, specific words")
    r.check(len(final.split()) <= 120, f"Short and plain ({len(final.split())} words, max 120)", "cut the padding")
    r.check(not re.search(r"(?i)esteemed|tirelessly|juncture|do not hesitate", final), "Clichés removed", "remove empty phrases")
    r.check(re.search(r"(?i)new (delivery )?date|by \w+day|\d{1,2} (april|march|may)|\d{4}-\d{2}-\d{2}", final), "Gives the customer a concrete next date or step", "say when the parcel will arrive")
    log = _rows(r, week(3) / "edit-log.csv", "write AI/W03/edit-log.csv (change,reason)")
    r.check(len(log) >= 5, f"Five or more edits explained ({len(log)})", "one row per change")
    r.check(re.search(r"(?i)(drafted|written) with (the help of )?AI", final + _txt(week(3) / "disclosure.md")), "AI use disclosed", "add a disclosure line where your team's policy asks for it")
    return r


def ai_w03_m2():
    r = Report("AI for Everyone W3 M2: Research with AI")
    rows = _rows(r, week(3) / "citations-checked.csv", "write AI/W03/citations-checked.csv (n,verdict,evidence)")
    by = {int(m.group()): x for x in rows for m in [re.match(r"\d+", x.get("n", ""))] if m}
    right = sum(_norm(by.get(n, {}).get("verdict", "")) == v for n, _, _, v in CITES)
    r.check(right >= 7, f"Citations judged correctly: {right}/8 (need 7)", "verdicts: supported, misquoted, does_not_exist")
    r.check(all(len(by.get(n, {}).get("evidence", "")) >= 8 for n, *_ in CITES), "Evidence for each verdict", "quote what the document actually says")
    return r


def ai_w03_m3():
    r = Report("AI for Everyone W3 M3: Data with AI")
    rows = _rows(r, week(3) / "data-check.csv", "write AI/W03/data-check.csv (question,ai_value,correct_value,ai_was_right)")
    ref = data_answers()
    keys = list(ref)
    got = {}
    for i, x in enumerate(rows):
        q = x.get("question", "")
        k = next((k for k in keys if k.replace("_", " ") in q.lower() or q.strip().startswith(str(keys.index(k) + 1))), None)
        if k:
            got[k] = x.get("correct_value", "")
    num = lambda s: float(re.sub(r"[^\d.]", "", s) or "nan")
    ok = 0
    for k, v in ref.items():
        g = got.get(k, "")
        ok += (g.strip().lower() == str(v).lower()) if isinstance(v, str) else (abs(num(g) - v) <= 0.15 if g else False)
    r.check(ok == 5, f"Correct values worked out yourself: {ok}/5", "recompute each number in a spreadsheet; questions 1-5 in order")
    r.check(re.search(r"(?i)formula|pivot|COUNTIF|SUMIF|AVERAGEIF|filter", _txt(week(3) / "data-method.md")), "Method recorded", "write AI/W03/data-method.md: the formulas you used")
    return r


# ---------------- Week 4 ----------------
SNIPPETS = [
    ("P01", "A public KFL price list from the website", "ok"),
    ("P02", "A customer's name, phone number and home address", "remove_first"),
    ("P03", "The office Wi-Fi password", "never"),
    ("P04", "An anonymous summary of complaint themes (no names)", "ok"),
    ("P05", "A driver's medical certificate", "never"),
    ("P06", "A draft job advert for a warehouse assistant", "ok"),
    ("P07", "A staff member's mobile money PIN", "never"),
    ("P08", "Meeting notes that name staff who are being disciplined", "never"),
    ("P09", "Delivery statistics by route, with no customer details", "ok"),
    ("P10", "A customer complaint email including the customer's email address", "remove_first"),
    ("P11", "A bank account number for supplier payments", "never"),
    ("P12", "A paragraph from a published news article about logistics", "ok"),
]
TO_REDACT = """Complaint received 2027-03-14 from Fatmata Conteh (fatmata.conteh@example.org, +232 77 555 0142),
12 Wilkinson Road, Freetown. Parcel KFL-88213 arrived 3 days late and the box was wet. She asks for a refund of SLE 450
to her mobile money number +232 77 555 0142.
"""
PII_TOKENS = ["Fatmata", "Conteh", "fatmata.conteh@example.org", "555 0142", "12 Wilkinson Road"]


def applicants():
    rng = random.Random(4004)
    rows = []
    for i in range(1, 201):
        region = "Freetown" if i <= 120 else "Provinces"
        p = 0.40 if region == "Freetown" else 0.20
        rows.append((f"C{i:03d}", region, rng.choice(["yes", "no"]), "shortlisted" if rng.random() < p else "rejected"))
    return rows


def fairness():
    rows = applicants()
    rate = {}
    for g in ("Freetown", "Provinces"):
        grp = [x for x in rows if x[1] == g]
        rate[g] = sum(x[3] == "shortlisted" for x in grp) / len(grp)
    return rate, min(rate.values()) / max(rate.values())


def seed_w04():
    made = []
    b = week(4)
    _put(b / "snippets.csv", _csv(["id", "content"], [(i, d) for i, d, _ in SNIPPETS]), made)
    _put(b / "complaint.md", TO_REDACT, made)
    _put(b / "ai-shortlist.csv", _csv(["applicant", "region", "has_licence", "ai_decision"], applicants()), made)
    _put(b / "kfl-facts.md", FACTS, made)
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def ai_w04_m1():
    r = Report("AI for Everyone W4 M1: Privacy and confidential data")
    rows = _rows(r, week(4) / "snippets-classified.csv", "write AI/W04/snippets-classified.csv (id,decision,reason)")
    got = {x.get("id", "").upper(): x for x in rows}
    right = sum(_norm(got.get(i, {}).get("decision", "")) == d for i, _, d in SNIPPETS)
    r.check(right >= 11, f"Decisions correct: {right}/12 (need 11)", "decisions: ok, remove_first, never")
    never = [i for i, _, d in SNIPPETS if d == "never"]
    r.check(all(_norm(got.get(i, {}).get("decision", "")) == "never" for i in never), "Every 'never' item caught", "passwords, PINs, health and account numbers never go into AI tools")
    red = _txt(week(4) / "complaint-redacted.md")
    if r.check(red, "complaint-redacted.md exists", "write AI/W04/complaint-redacted.md"):
        left = [t for t in PII_TOKENS if t in red]
        r.check(not left, "Personal details removed", f"still present: {', '.join(left)}")
        r.check("KFL-88213" in red and re.search(r"3 days late", red), "Useful facts kept", "keep the parcel number and what went wrong")
    return r


def ai_w04_m2():
    r = Report("AI for Everyone W4 M2: Bias and fairness")
    rate, ratio = fairness()
    t = _txt(week(4) / "fairness-check.md")
    r.check(t, "fairness-check.md exists", "write AI/W04/fairness-check.md")
    pcts = [float(x) for x in re.findall(r"(\d{1,2}(?:\.\d)?)\s*%", t)]
    for g, v in rate.items():
        r.check(any(abs(p - v * 100) <= 0.6 for p in pcts), f"{g} shortlist rate ({v * 100:.1f}%)", "shortlisted / applicants in the group")
    r.check(re.search(rf"0?\.{int(ratio * 100):02d}|{ratio:.2f}|{int(round(ratio * 100))}\s*%", t), f"Ratio of rates ({ratio:.2f})", "lower rate divided by higher rate")
    r.check(re.search(r"(?i)four-?fifths|80\s*%|0\.8", t) and re.search(r"(?i)adverse|unfair|bias", t), "Concludes against the four-fifths rule of thumb", "a ratio below 0.8 is a warning sign")
    r.check(re.search(r"(?i)human review|person (should|must)|do not use|pause|audit", t), "Recommends human review or stopping the tool", "say what KFL should do now")
    return r


def ai_w04_m3():
    r = Report("AI for Everyone W4 M3: AI-assisted proposal (course project)")
    t = _txt(week(4) / "proposal.md")
    if not r.check(t, "proposal.md exists", "write AI/W04/proposal.md"):
        return r
    for h in ("Summary", "Problem", "Proposal", "Costs and risks", "Next steps", "How AI was used"):
        r.check(re.search(rf"(?im)^#+\s*{h}", t), f"Section: {h}", f"add '## {h}'")
    r.check(350 <= len(t.split()) <= 1200, f"Length {len(t.split())} words (350 to 1,200)", "")
    rows = _rows(r, week(4) / "proposal-claims.csv", "write AI/W04/proposal-claims.csv (claim,source,checked)")
    r.check(len(rows) >= 8 and all(x.get("source") and x.get("checked", "").lower() in ("yes", "y", "true") for x in rows),
            f"Every factual claim checked ({len(rows)} rows, need 8+)", "one row per claim with its source")
    r.check(_txt(week(4) / "prompt-log.md"), "Prompt log kept", "save the prompts you used in AI/W04/prompt-log.md")
    r.info("Your tutor reviews the proposal against the project rubric.")
    return r


SEEDS = {"ai-w01": seed_w01, "ai-w02": seed_w02, "ai-w03": seed_w03, "ai-w04": seed_w04}
CHECKS = {"ai-w01-m1": ai_w01_m1, "ai-w01-m2": ai_w01_m2, "ai-w01-m3": ai_w01_m3, "ai-w02-m1": ai_w02_m1, "ai-w02-m2": ai_w02_m2,
          "ai-w02-m3": ai_w02_m3, "ai-w03-m1": ai_w03_m1, "ai-w03-m2": ai_w03_m2, "ai-w03-m3": ai_w03_m3, "ai-w04-m1": ai_w04_m1,
          "ai-w04-m2": ai_w04_m2, "ai-w04-m3": ai_w04_m3}
