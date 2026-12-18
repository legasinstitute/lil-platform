"""Data Analysis: KFL delivery data (Jan-Jun 2027), practice files and checks. Files live in Documents/LIL/DATA/D<n> and DATA/CAP.
All companies, people and figures are invented for practice."""
import functools
import math
import random
import re
import sqlite3
import statistics
from collections import Counter, defaultdict

from .it_support import _csv, _norm, _put, _rows, _txt
from .paths import lil_home
from .report import Report

OFFICES = ["Freetown", "Accra", "Lagos", "Nairobi"]
FIRST = ["Aminata", "Kwame", "Ngozi", "Wanjiru", "Mohamed", "Efua", "Chidi", "Otieno", "Fatmata", "Kofi", "Amara", "Njeri"]
LAST = ["Kamara", "Mensah", "Okafor", "Kamau", "Sesay", "Asante", "Eze", "Odhiambo", "Bangura", "Boateng", "Bello", "Wambui"]


def d(n):
    return lil_home() / "DATA" / f"D{n}"


def cap():
    return lil_home() / "DATA" / "CAP"


def _done(b, made):
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def _heads(text):
    return [h.strip().lower() for h in re.findall(r"(?m)^##\s+(.+?)\s*$", text)]


def _proof(r, path, need, words=250):
    t = _txt(path)
    hs = _heads(t)
    r.check(all(any(h.startswith(n) for h in hs) for n in need), f"{path.name} has sections: " + ", ".join(need), "use ## headings with these names")
    n = len(t.split())
    r.check(n >= words, f"{path.name} is {words}+ words ({n})", "write enough for a manager to act on it")
    return t


def _num(v):
    try:
        return float(str(v).replace(",", "").replace("%", "").replace("$", "").strip())
    except ValueError:
        return None


def _close(a, b, tol=0.01):
    return a is not None and abs(a - b) <= max(tol, abs(b) * 0.001)


# ---------- data ----------
def customers():
    rng = random.Random(901)
    return [(f"C{i:03d}", f"{rng.choice(FIRST)} {rng.choice(LAST)}" if i % 3 else f"{rng.choice(LAST)} Trading", "individual" if i % 3 else "business",
             OFFICES[i % 4], f"2026-{1 + i % 12:02d}-{1 + i % 27:02d}") for i in range(1, 201)]


def drivers():
    rng = random.Random(902)
    return [(f"D{i:02d}", f"{rng.choice(FIRST)} {rng.choice(LAST)}", OFFICES[i % 4], rng.choice(["motorbike", "van", "truck"])) for i in range(1, 25)]


SPEED = {"Freetown": 1.05, "Accra": 0.95, "Lagos": 1.15, "Nairobi": 0.9}


@functools.lru_cache(maxsize=1)
def _deliv():
    rng = random.Random(903)
    cs, ds = customers()[:190], drivers()
    cw = [rng.paretovariate(1.6) for _ in cs]
    by_off = defaultdict(list)
    for x in ds:
        by_off[x[2]].append(x[0])
    dw = {o: [rng.uniform(0.6, 1.6) for _ in v] for o, v in by_off.items()}
    rows = []
    for i in range(1, 3001):
        m = rng.choices(range(1, 7), [14, 15, 16, 17, 18, 20])[0]
        day = rng.randint(1, 28)
        c = rng.choices(cs, cw)[0]
        office = c[3]
        drv = rng.choices(by_off[office], dw[office])[0]
        route = rng.choices(["city", "regional"], [2, 1])[0]
        promised = 24 if route == "city" else 72
        weight = round(rng.uniform(0.5, 40), 1)
        actual = round(promised * SPEED[office] * rng.uniform(0.55, 1.2) + weight * 0.12 + (6 if drv.endswith("3") else 0), 1)
        fee = round((4 if route == "city" else 9) + weight * (0.35 if route == "city" else 0.6), 2)
        status = "returned" if rng.random() < 0.025 else "delivered"
        rating = "" if (rng.random() < 0.2 or status == "returned") else str(max(1, min(5, round(5 - max(0, actual - promised) / 8 - rng.random()))))
        rows.append([f"K{i:05d}", f"2027-{m:02d}-{day:02d}", office, route, c[0], drv, rng.randint(1, 6), weight, fee, promised,
                     actual if status == "delivered" else "", status, rating])
    rows.sort(key=lambda r: (r[1], r[0]))
    return tuple(tuple(r) for r in rows)


def deliveries():
    return [list(r) for r in _deliv()]


DHEAD = ["delivery_id", "date", "office", "route", "customer_id", "driver_id", "parcels", "weight_kg", "fee_usd", "promised_hours", "actual_hours", "status", "rating"]


def _dicts():
    return [dict(zip(DHEAD, r)) for r in deliveries()]


def on_time(x):
    return x["status"] == "delivered" and x["actual_hours"] != "" and x["actual_hours"] <= x["promised_hours"]


def build_db(path):
    if path.exists():
        path.unlink()
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript("""
CREATE TABLE customers (customer_id TEXT PRIMARY KEY, name TEXT NOT NULL, segment TEXT NOT NULL, office TEXT NOT NULL, signup_date TEXT NOT NULL);
CREATE TABLE drivers (driver_id TEXT PRIMARY KEY, name TEXT NOT NULL, office TEXT NOT NULL, vehicle TEXT NOT NULL);
CREATE TABLE deliveries (delivery_id TEXT PRIMARY KEY, date TEXT NOT NULL, office TEXT NOT NULL, route TEXT NOT NULL,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id), driver_id TEXT NOT NULL REFERENCES drivers(driver_id),
  parcels INTEGER, weight_kg REAL, fee_usd REAL, promised_hours REAL, actual_hours REAL, status TEXT, rating INTEGER);
""")
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", customers())
    con.executemany("INSERT INTO drivers VALUES (?,?,?,?)", drivers())
    con.executemany("INSERT INTO deliveries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [r[:10] + [r[10] if r[10] != "" else None, r[11], int(r[12]) if r[12] else None] for r in deliveries()])
    con.commit()
    con.close()


def _db():
    con = sqlite3.connect(":memory:")
    p = lil_home() / "DATA" / "_ref.db"
    if not p.exists():
        build_db(p)
    src = sqlite3.connect(p)
    src.backup(con)
    src.close()
    return con


def _deliv_csv():
    return _csv(DHEAD, deliveries())


# ---------- D1 thinking with data ----------
QTYPES = [("Q1", "How many deliveries did Lagos make in March?", "descriptive"), ("Q2", "Why did Nairobi's ratings drop in May?", "diagnostic"),
          ("Q3", "How many parcels will Accra handle next December?", "predictive"), ("Q4", "Which route plan should Freetown use to cut late deliveries?", "prescriptive"),
          ("Q5", "What was the average fee per delivery last quarter?", "descriptive"), ("Q6", "What caused the spike in returned parcels in April?", "diagnostic"),
          ("Q7", "Which customers are likely to stop using KFL this year?", "predictive"), ("Q8", "How many extra drivers should Lagos hire to meet the 95% on-time target?", "prescriptive")]
COLTYPES = [("delivery_id", "identifier"), ("date", "datetime"), ("office", "nominal"), ("route", "nominal"), ("parcels", "discrete"),
            ("weight_kg", "continuous"), ("fee_usd", "continuous"), ("actual_hours", "continuous"), ("status", "nominal"), ("rating", "ordinal")]


def seed_d1():
    made, b = [], d(1)
    _put(b / "questions.csv", _csv(["id", "question"], [(i, q) for i, q, _ in QTYPES]), made)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    return _done(b, made)


def _classify(r, path, want, col, need, vocab, idcol="id"):
    rows = _rows(r, path, f"write {path.relative_to(lil_home()).as_posix()} ({idcol},{col})")
    got = {x.get(idcol, "").upper(): _norm(x.get(col)) for x in rows}
    ok = sum(got.get(i.upper()) == v for i, v in want.items())
    r.check(ok >= need, f"Right: {ok}/{len(want)} (need {need})", "use: " + ", ".join(sorted(set(vocab))))


def da_d1_m1():
    r = Report("Data D1 Mission 1: Four kinds of question")
    _classify(r, d(1) / "question-types.csv", {i: v for i, _, v in QTYPES}, "type", 7, [v for *_, v in QTYPES])
    return r


def da_d1_m2():
    r = Report("Data D1 Mission 2: Know your columns")
    _classify(r, d(1) / "column-types.csv", dict(COLTYPES), "type", 9, [v for _, v in COLTYPES], idcol="column")
    return r


def da_d1_m3():
    r = Report("Data D1 Mission 3: An analysis plan (module proof)")
    _proof(r, d(1) / "analysis-plan.md", ["question", "stakeholders", "data", "metrics", "method", "risks"])
    return r


# ---------- D2 spreadsheets ----------
def d2_answers():
    x = _dicts()
    dl = [r for r in x if r["status"] == "delivered"]
    months = Counter(r["date"][5:7] for r in x)
    return {"q1": len([r for r in x if r["office"] == "Lagos"]), "q2": round(statistics.mean(r["fee_usd"] for r in x if r["office"] == "Accra"), 2),
            "q3": round(100 * sum(on_time(r) for r in dl) / len(dl), 1), "q4": int(max(months, key=lambda k: (months[k], k)))}


def office_month():
    c = Counter((r["office"], int(r["date"][5:7])) for r in _dicts())
    return {(o, m): c[(o, m)] for o in OFFICES for m in range(1, 7)}


def office_ontime():
    out = {}
    for o in OFFICES:
        dl = [r for r in _dicts() if r["office"] == o and r["status"] == "delivered"]
        out[o] = round(100 * sum(on_time(r) for r in dl) / len(dl), 1)
    return out


def seed_d2():
    made, b = [], d(2)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "questions.md", "# Questions\n\n- q1: How many deliveries did Lagos make (all statuses)?\n- q2: Average fee_usd for Accra (2 decimals)?\n"
         "- q3: On-time rate of delivered parcels, in % with 1 decimal (on time = actual_hours <= promised_hours)?\n- q4: Which month number (1-6) had the most deliveries?\n", made)
    return _done(b, made)


def _answers(r, path):
    rows = _rows(r, path, f"write {path.relative_to(lil_home()).as_posix()} (question,answer)")
    return {x.get("question", "").lower(): x.get("answer", "") for x in rows}


def da_d2_m1():
    r = Report("Data D2 Mission 1: Answers from a spreadsheet")
    got, want = _answers(r, d(2) / "answers.csv"), d2_answers()
    ok = sum(_close(_num(got.get(k)), float(v), 0.051) for k, v in want.items())
    r.check(ok == 4, f"Answers right: {ok}/4", "use COUNTIF, AVERAGEIF and a helper column for on time")
    return r


def da_d2_m2():
    r = Report("Data D2 Mission 2: Pivot by office and month")
    rows = _rows(r, d(2) / "pivot.csv", "write DATA/D2/pivot.csv (office,1,2,3,4,5,6)")
    got = {x.get("office", "").strip().title(): x for x in rows}
    ok = sum(_num(got.get(o, {}).get(str(m))) == n for (o, m), n in office_month().items())
    r.check(ok == 24, f"Pivot cells right: {ok}/24", "count of deliveries; offices as rows, months 1-6 as columns")
    return r


def da_d2_m3():
    r = Report("Data D2 Mission 3: Spreadsheet report (module proof)")
    t = _proof(r, d(2) / "spreadsheet-report.md", ["summary", "method", "on-time by office", "recommendation"])
    flat = t.replace(",", "")
    ok = sum(f"{v:.1f}" in flat for v in office_ontime().values())
    r.check(ok == 4, f"On-time rate stated for every office ({ok}/4)", "1 decimal place, from your spreadsheet")
    return r


# ---------- D3 SQL ----------
SQL = {
    "m1": [("q01", "SELECT COUNT(*) FROM deliveries WHERE office = 'Nairobi'"),
           ("q02", "SELECT delivery_id, fee_usd FROM deliveries ORDER BY fee_usd DESC, delivery_id LIMIT 5"),
           ("q03", "SELECT COUNT(*) FROM deliveries WHERE status = 'returned'"),
           ("q04", "SELECT name FROM drivers WHERE office = 'Accra' ORDER BY name"),
           ("q05", "SELECT ROUND(SUM(fee_usd), 2) FROM deliveries WHERE date BETWEEN '2027-03-01' AND '2027-03-31'")],
    "m2": [("q06", "SELECT office, COUNT(*) FROM deliveries GROUP BY office ORDER BY office"),
           ("q07", "SELECT route, ROUND(AVG(actual_hours), 1) FROM deliveries WHERE status = 'delivered' GROUP BY route ORDER BY route"),
           ("q08", "SELECT d.name, COUNT(*) AS n FROM deliveries x JOIN drivers d ON d.driver_id = x.driver_id GROUP BY d.driver_id ORDER BY n DESC, d.name LIMIT 3"),
           ("q09", "SELECT c.segment, ROUND(SUM(x.fee_usd), 2) FROM deliveries x JOIN customers c ON c.customer_id = x.customer_id GROUP BY c.segment ORDER BY c.segment"),
           ("q10", "SELECT driver_id FROM deliveries WHERE status = 'delivered' GROUP BY driver_id HAVING AVG(actual_hours > promised_hours) > 0.4 ORDER BY driver_id")],
    "m3": [("q11", "WITH m AS (SELECT substr(date, 1, 7) AS month, ROUND(SUM(fee_usd), 2) AS revenue FROM deliveries GROUP BY month) SELECT month, revenue FROM m ORDER BY month"),
           ("q12", "SELECT customer_id FROM deliveries GROUP BY customer_id HAVING SUM(fee_usd) > (SELECT AVG(t) FROM (SELECT SUM(fee_usd) AS t FROM deliveries GROUP BY customer_id)) ORDER BY customer_id"),
           ("q13", "SELECT office, driver_id, n FROM (SELECT office, driver_id, COUNT(*) AS n, RANK() OVER (PARTITION BY office ORDER BY COUNT(*) DESC) AS rk FROM deliveries GROUP BY office, driver_id) WHERE rk = 1 ORDER BY office, driver_id"),
           ("q14", "SELECT c.customer_id FROM customers c LEFT JOIN deliveries x ON x.customer_id = c.customer_id WHERE x.delivery_id IS NULL ORDER BY c.customer_id")],
}
SQL_TASKS = {
    "q01": "How many deliveries did the Nairobi office make?", "q02": "The five most expensive deliveries: delivery_id and fee_usd, highest first (ties by delivery_id).",
    "q03": "How many deliveries were returned?", "q04": "Names of drivers in Accra, A to Z.", "q05": "Total fee_usd in March 2027, rounded to 2 decimals.",
    "q06": "Number of deliveries per office, offices A to Z.", "q07": "Average actual_hours of delivered parcels per route, 1 decimal, routes A to Z.",
    "q08": "Names and delivery counts of the three busiest drivers (ties by name).", "q09": "Total fee_usd per customer segment, 2 decimals, segments A to Z.",
    "q10": "driver_id of drivers whose share of late deliveries (delivered only) is above 40%.", "q11": "Revenue per month (YYYY-MM) using a CTE, months in order.",
    "q12": "customer_id of customers whose total spend is above the average customer's total, A to Z.", "q13": "The busiest driver in each office (office, driver_id, count), using a window function.",
    "q14": "customer_id of customers with no deliveries at all, A to Z."}


def _norm_rows(rows):
    return [tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in rows]


def _sql_check(r, group):
    con = _db()
    for q, ref in SQL[group]:
        p = d(3) / f"{q}.sql"
        if not p.is_file():
            r.check(False, f"{q}.sql exists", f"write DATA/D3/{q}.sql")
            continue
        try:
            got = _norm_rows(con.execute(_txt(p)).fetchall())
        except sqlite3.Error as e:
            r.check(False, f"{q}.sql runs", f"SQLite error: {e}")
            continue
        want = _norm_rows(con.execute(ref).fetchall())
        r.check(got == want, f"{q}.sql returns the right rows", SQL_TASKS[q])
    con.close()


def seed_d3():
    made, b = [], d(3)
    p = b / "kfl.db"
    if not p.exists():
        build_db(p)
        made.append(p.name)
    _put(b / "tasks.md", "# SQL tasks (one query per file, e.g. q01.sql)\n\n" + "".join(f"- {k}: {v}\n" for k, v in SQL_TASKS.items()), made)
    return _done(b, made)


def da_d3_m1():
    r = Report("Data D3 Mission 1: SELECT, WHERE and ORDER BY")
    _sql_check(r, "m1")
    return r


def da_d3_m2():
    r = Report("Data D3 Mission 2: GROUP BY and JOIN")
    _sql_check(r, "m2")
    return r


def da_d3_m3():
    r = Report("Data D3 Mission 3: CTEs, subqueries and windows (module proof)")
    _sql_check(r, "m3")
    _proof(r, d(3) / "sql-notes.md", ["questions answered", "findings", "query explanations"], 200)
    return r


# ---------- D4 database design ----------
CARD = [("E1", "A customer can place many orders; each order belongs to one customer.", "one_to_many"),
        ("E2", "An order can contain many products; a product can appear in many orders.", "many_to_many"),
        ("E3", "Each driver has exactly one staff ID card; each card belongs to one driver.", "one_to_one"),
        ("E4", "An office employs many drivers; each driver works for one office.", "one_to_many"),
        ("E5", "A delivery can have many status updates; each update is for one delivery.", "one_to_many"),
        ("E6", "Drivers can hold many licences classes; each licence class is held by many drivers.", "many_to_many")]
FLAT = [("O1", "2027-02-01", "C1", "Gold Coast Traders", "Accra", "P1", "Cold box", 2, 15.0), ("O1", "2027-02-01", "C1", "Gold Coast Traders", "Accra", "P2", "Envelope", 10, 0.5),
        ("O2", "2027-02-02", "C2", "Aminata Kamara", "Freetown", "P2", "Envelope", 3, 0.5), ("O3", "2027-02-02", "C1", "Gold Coast Traders", "Accra", "P3", "Medium box", 1, 4.0)]


def seed_d4():
    made, b = [], d(4)
    _put(b / "relationships.csv", _csv(["id", "statement"], [(i, s) for i, s, _ in CARD]), made)
    _put(b / "orders-flat.csv", _csv(["order_id", "order_date", "customer_id", "customer_name", "customer_city", "product_id", "product_name", "quantity", "unit_price"], FLAT), made)
    return _done(b, made)


def da_d4_m1():
    r = Report("Data D4 Mission 1: Relationships")
    _classify(r, d(4) / "cardinality.csv", {i: v for i, _, v in CARD}, "cardinality", 5, [v for *_, v in CARD])
    return r


def _schema(r, path):
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(_txt(path))
    except sqlite3.Error as e:
        r.check(False, f"{path.name} runs in SQLite", str(e))
        return None
    r.check(bool(_txt(path)), f"{path.name} runs in SQLite", f"write DATA/D4/{path.name}")
    return con


def da_d4_m2():
    r = Report("Data D4 Mission 2: A normalised schema")
    con = _schema(r, d(4) / "schema.sql")
    if not con:
        return r
    tables = {x[0] for x in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    r.check({"customers", "products", "orders", "order_items"} <= tables, "Tables customers, products, orders, order_items", "split the flat file into four tables")
    pk = {t: [c[1] for c in con.execute(f"PRAGMA table_info({t})") if c[5]] for t in tables}
    r.check(all(pk.get(t) for t in ("customers", "products", "orders")) and len(pk.get("order_items", [])) >= 1, "Every table has a primary key", "PRIMARY KEY on each id")
    fk = {t: {x[2] for x in con.execute(f"PRAGMA foreign_key_list({t})")} for t in tables}
    r.check("customers" in fk.get("orders", set()) and {"orders", "products"} <= fk.get("order_items", set()), "Foreign keys link orders to customers and items to orders and products",
            "REFERENCES customers(customer_id) etc.")
    cols = {c[1] for c in con.execute("PRAGMA table_info(orders)")} if "orders" in tables else set()
    r.check("customer_name" not in cols and "product_name" not in cols, "No repeated customer or product details in orders", "names live only in their own tables")
    con.close()
    return r


def da_d4_m3():
    r = Report("Data D4 Mission 3: KFL data model (module proof)")
    t = _txt(d(4) / "erd.md")
    r.check("erDiagram" in t and len(re.findall(r"\|\|--|\}o--|\|o--|\}\|--", t)) >= 3, "Mermaid ER diagram with 3+ relationships", "```mermaid erDiagram ...```")
    _proof(r, d(4) / "data-model.md", ["entities", "keys", "relationships", "constraints", "decisions"], 250)
    return r


# ---------- D5 Python and pandas ----------
def office_summary():
    out = {}
    for o in OFFICES:
        x = [r for r in _dicts() if r["office"] == o]
        rt = [int(r["rating"]) for r in x if r["rating"]]
        out[o] = (len(x), round(sum(r["fee_usd"] for r in x), 2), round(statistics.mean(rt), 2))
    return out


def driver_perf():
    names = {i: n for i, n, *_ in drivers()}
    out = {}
    for drv in sorted(names):
        dl = [r for r in _dicts() if r["driver_id"] == drv and r["status"] == "delivered"]
        out[drv] = (names[drv], len(dl), round(sum(on_time(r) for r in dl) / len(dl), 3))
    return out


def monthly():
    out = {}
    for r in _dicts():
        k = r["date"][:7]
        n, rev = out.get(k, (0, 0.0))
        out[k] = (n + 1, rev + r["fee_usd"])
    return {k: (n, round(v, 2)) for k, (n, v) in sorted(out.items())}


def seed_d5():
    made, b = [], d(5)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "drivers.csv", _csv(["driver_id", "name", "office", "vehicle"], drivers()), made)
    return _done(b, made)


def _script(r, base):
    ok = any(base.glob("*.py")) or any(base.glob("*.ipynb"))
    r.check(ok, "Your Python script or notebook is saved in the folder", "save the .py or .ipynb that produced the file")


def da_d5_m1():
    r = Report("Data D5 Mission 1: pandas basics")
    rows = _rows(r, d(5) / "office_summary.csv", "write DATA/D5/office_summary.csv (office,deliveries,total_fee,avg_rating)")
    got = {x.get("office", ""): x for x in rows}
    ok = sum(_num(got.get(o, {}).get("deliveries")) == n and _close(_num(got.get(o, {}).get("total_fee")), f) and _close(_num(got.get(o, {}).get("avg_rating")), a, 0.006)
             for o, (n, f, a) in office_summary().items())
    r.check(ok == 4, f"Office rows right: {ok}/4", "groupby office: count, sum of fee_usd, mean of rating (ignore blanks)")
    _script(r, d(5))
    return r


def da_d5_m2():
    r = Report("Data D5 Mission 2: groupby and merge")
    rows = _rows(r, d(5) / "driver_performance.csv", "write DATA/D5/driver_performance.csv (driver_id,name,deliveries,on_time_rate)")
    got = {x.get("driver_id", "").upper(): x for x in rows}
    ok = sum(got.get(i, {}).get("name") == n and _num(got.get(i, {}).get("deliveries")) == c and _close(_num(got.get(i, {}).get("on_time_rate")), t, 0.0011)
             for i, (n, c, t) in driver_perf().items())
    r.check(ok >= 23, f"Driver rows right: {ok}/24", "delivered only; on_time_rate as a fraction 0-1, 3 decimals; merge names from drivers.csv")
    return r


def da_d5_m3():
    r = Report("Data D5 Mission 3: Monthly trend script (module proof)")
    rows = _rows(r, d(5) / "monthly_trend.csv", "write DATA/D5/monthly_trend.csv (month,deliveries,revenue)")
    got = {x.get("month", ""): x for x in rows}
    ok = sum(_num(got.get(k, {}).get("deliveries")) == n and _close(_num(got.get(k, {}).get("revenue")), v) for k, (n, v) in monthly().items())
    r.check(ok == 6, f"Months right: {ok}/6", "month as YYYY-MM")
    _script(r, d(5))
    _proof(r, d(5) / "README.md", ["purpose", "how to run", "inputs", "outputs"], 120)
    return r


# ---------- D6 cleaning ----------
ALIASES = {"Freetown": ["Freetown", "freetown", "FREETOWN ", "Fre-town"], "Accra": ["Accra", "accra", " Accra"], "Lagos": ["Lagos", "LAGOS", "Lagos "], "Nairobi": ["Nairobi", "nairobi", "Nrb"]}


def messy():
    rng = random.Random(904)
    base = deliveries()[:400]
    out = []
    for i, r in enumerate(base):
        r = list(r)
        r[2] = ALIASES[r[2]][i % len(ALIASES[r[2]])]
        if i % 9 == 0:
            y, m, dd = r[1].split("-")
            r[1] = f"{dd}/{m}/{y}"
        if i % 37 == 5:
            r[7] = -abs(r[7])
        out.append(r)
        if i % 25 == 3:
            out.append(list(r))
    rng.shuffle(out)
    return out


def clean_expected():
    seen, out = set(), {}
    for r in messy():
        if r[0] in seen:
            continue
        seen.add(r[0])
        if r[7] < 0:
            continue
        orig = {x[0]: x for x in _deliv()}[r[0]]
        out[r[0]] = (orig[1], orig[2])
    return out


def profile_answers():
    m = messy()
    return {"q1": len(m), "q2": len(m) - len({r[0] for r in m}), "q3": sum(1 for r in m if r[12] == ""),
            "q4": len({r[2] for r in m}), "q5": len({r[0] for r in m if r[7] < 0})}


def seed_d6():
    made, b = [], d(6)
    _put(b / "deliveries-messy.csv", _csv(DHEAD, messy()), made)
    _put(b / "questions.md", "# Profiling questions\n\n- q1: How many rows (excluding header)?\n- q2: How many rows are exact duplicates of an earlier row?\n"
         "- q3: How many rows have no rating?\n- q4: How many different spellings of office are there?\n- q5: How many distinct deliveries have a negative weight?\n", made)
    return _done(b, made)


def da_d6_m1():
    r = Report("Data D6 Mission 1: Profiling messy data")
    got = _answers(r, d(6) / "profile-answers.csv")
    ok = sum(_num(got.get(k)) == v for k, v in profile_answers().items())
    r.check(ok >= 4, f"Profile answers right: {ok}/5 (need 4)", "count rows, duplicates, blanks, distinct values, invalid values")
    return r


def da_d6_m2():
    r = Report("Data D6 Mission 2: Clean it")
    rows = _rows(r, d(6) / "deliveries-clean.csv", "write DATA/D6/deliveries-clean.csv (same columns)")
    want = clean_expected()
    got = {x.get("delivery_id", ""): x for x in rows}
    r.check(len(rows) == len(want) and set(got) == set(want), f"{len(rows)} rows: duplicates and negative weights removed (want {len(want)})",
            "drop exact duplicates and rows with weight_kg below 0")
    ok = sum(got.get(i, {}).get("date") == dt and got.get(i, {}).get("office") == o for i, (dt, o) in want.items())
    r.check(ok == len(want), f"Dates ISO and offices standardised: {ok}/{len(want)}", "dates YYYY-MM-DD; offices Freetown, Accra, Lagos, Nairobi")
    return r


def da_d6_m3():
    r = Report("Data D6 Mission 3: Cleaning log and data dictionary (module proof)")
    _proof(r, d(6) / "cleaning-log.md", ["source", "problems found", "rules applied", "rows removed", "checks"], 200)
    rows = _rows(r, d(6) / "data-dictionary.csv", "write DATA/D6/data-dictionary.csv (column,type,description,allowed_values)")
    cols = {x.get("column", "") for x in rows if len(x.get("description", "")) >= 10}
    r.check(set(DHEAD) <= cols, f"Every column described ({len(set(DHEAD) & cols)}/{len(DHEAD)})", "one row per column with a real description")
    return r


# ---------- D7 statistics ----------
def lagos_hours():
    return [r["actual_hours"] for r in _dicts() if r["office"] == "Lagos" and r["status"] == "delivered" and r["route"] == "city"]


def p90(v):
    s = sorted(v)
    k = 0.9 * (len(s) - 1)
    f = math.floor(k)
    return s[f] + (s[min(f + 1, len(s) - 1)] - s[f]) * (k - f)


def desc_answers():
    v = lagos_hours()
    return {"q1": round(statistics.mean(v), 2), "q2": round(statistics.median(v), 2), "q3": round(statistics.stdev(v), 2), "q4": round(p90(v), 2), "q5": len(v)}


AB = {"A": (420, 331), "B": (410, 352)}


def ab_rows():
    rows = []
    for g, (n, k) in AB.items():
        rows += [(f"{g}{i:03d}", g, 1 if i < k else 0) for i in range(n)]
    return rows


def ab_answers():
    (na, ka), (nb, kb) = AB["A"], AB["B"]
    pa, pb = ka / na, kb / nb
    p = (ka + kb) / (na + nb)
    z = (pb - pa) / math.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    pv = math.erfc(abs(z) / math.sqrt(2))
    return {"q1": round(pa, 3), "q2": round(pb, 3), "q3": round(pb - pa, 3), "q4": round(z, 2), "q5": round(pv, 3), "q6": "yes" if pv < 0.05 else "no"}


def corr():
    x = [r for r in _dicts() if r["status"] == "delivered"]
    return round(statistics.correlation([r["weight_kg"] for r in x], [r["actual_hours"] for r in x]), 3)


def seed_d7():
    made, b = [], d(7)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "ab-test.csv", _csv(["parcel", "group", "on_time"], ab_rows()), made)
    _put(b / "questions.md", "# Questions\n\nDescriptive (Lagos, city route, delivered; actual_hours), descriptive-answers.csv:\n- q1 mean, q2 median, q3 sample standard deviation, q4 90th percentile (linear interpolation), q5 count. 2 decimals.\n\n"
         "A/B test (ab-test.csv), ab-answers.csv:\n- q1 on-time rate A, q2 rate B (3 decimals), q3 B minus A, q4 two-proportion z statistic (pooled, 2 decimals), q5 two-sided p-value (3 decimals), q6 significant at 5%? yes/no\n\n"
         "Correlation, in stats-report.md: Pearson r between weight_kg and actual_hours for delivered parcels (3 decimals).\n", made)
    return _done(b, made)


def da_d7_m1():
    r = Report("Data D7 Mission 1: Describing data")
    got = _answers(r, d(7) / "descriptive-answers.csv")
    ok = sum(_close(_num(got.get(k)), v, 0.011) for k, v in desc_answers().items())
    r.check(ok >= 4, f"Descriptive statistics right: {ok}/5 (need 4)", "mean, median, sample standard deviation, 90th percentile, count")
    return r


def da_d7_m2():
    r = Report("Data D7 Mission 2: Comparing two groups")
    got, want = _answers(r, d(7) / "ab-answers.csv"), ab_answers()
    ok = sum((_norm(got.get(k)) == v) if isinstance(v, str) else _close(_num(got.get(k)), v, 0.006) for k, v in want.items())
    r.check(ok >= 5, f"A/B answers right: {ok}/6 (need 5)", "pooled two-proportion z test")
    return r


def da_d7_m3():
    r = Report("Data D7 Mission 3: Statistics report (module proof)")
    t = _proof(r, d(7) / "stats-report.md", ["question", "data", "method", "results", "limitations", "recommendation"])
    r.check(f"{corr():.3f}" in t or f"{corr():.2f}" in t, "Reports the weight and delivery-time correlation", "compute Pearson r")
    r.check(re.search(r"(?i)causation|cause", t), "Explains that correlation is not causation", "say what the correlation does and does not show")
    return r


# ---------- D8 visualisation ----------
CHARTQ = [("V1", "Compare deliveries across four offices.", "bar"), ("V2", "Show revenue each month for six months.", "line"),
          ("V3", "Show how weight relates to delivery time.", "scatter"), ("V4", "Show the spread of delivery times.", "histogram"),
          ("V5", "Show the share of city versus regional routes.", "pie"), ("V6", "Show on-time rate by office and month.", "heatmap"),
          ("V7", "Compare delivery-time spread between offices.", "box"), ("V8", "Show one headline number: on-time rate this month.", "kpi")]


def _pngs(base):
    return [p for p in base.glob("*.png") if p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"] if base.is_dir() else []


def seed_d8():
    made, b = [], d(8)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "chart-questions.csv", _csv(["id", "question"], [(i, q) for i, q, _ in CHARTQ]), made)
    return _done(b, made)


def da_d8_m1():
    r = Report("Data D8 Mission 1: The right chart")
    _classify(r, d(8) / "chart-choices.csv", {i: v for i, _, v in CHARTQ}, "chart", 7, [v for *_, v in CHARTQ])
    return r


def da_d8_m2():
    r = Report("Data D8 Mission 2: Building charts")
    p = _pngs(d(8) / "charts")
    r.check(len(p) >= 4, f"Four or more PNG charts in DATA/D8/charts/ ({len(p)})", "save with plt.savefig('charts/name.png', dpi=150)")
    t = _txt(d(8) / "charts.md")
    r.check(sum(x.name in t for x in p) >= 4, "charts.md describes each chart by file name", "one line per chart: file, question, insight")
    return r


def kpis():
    x = _dicts()
    dl = [r for r in x if r["status"] == "delivered"]
    rt = [int(r["rating"]) for r in x if r["rating"]]
    return {"deliveries": len(x), "revenue_usd": round(sum(r["fee_usd"] for r in x), 2), "on_time_rate_pct": round(100 * sum(on_time(r) for r in dl) / len(dl), 1),
            "avg_rating": round(statistics.mean(rt), 2), "returned": sum(r["status"] == "returned" for r in x)}


def da_d8_m3():
    r = Report("Data D8 Mission 3: A KFL dashboard (module proof)")
    b = d(8) / "dashboard"
    has = (b / "dashboard.png").is_file() or (b / "dashboard.html").is_file()
    r.check(has, "dashboard.png or dashboard.html in DATA/D8/dashboard/", "build in Python, Calc or Metabase and export")
    t = _proof(r, b / "dashboard-spec.md", ["audience", "questions", "kpis", "charts", "data source", "refresh"], 200)
    flat = t.replace(",", "")
    k = kpis()
    r.check(str(k["deliveries"]) in flat and f"{k['on_time_rate_pct']:.1f}" in flat, "Spec states total deliveries and on-time rate", "KPI values as on the dashboard")
    return r


# ---------- D9 storytelling ----------
def headlines():
    k, oo = kpis(), office_ontime()
    best = max(oo, key=oo.get)
    worst = min(oo, key=oo.get)
    return [("H1", f"{best} has the highest on-time rate of the four offices.", "supported"),
            ("H2", f"{worst} has the highest on-time rate of the four offices.", "unsupported"),
            ("H3", f"KFL made {k['deliveries']} deliveries from January to June 2027.", "supported"),
            ("H4", "Ratings prove that faster drivers cause customers to spend more.", "misleading"),
            ("H5", f"Returned parcels were {k['returned']} of {k['deliveries']}.", "supported"),
            ("H6", "Revenue doubled from January to June.", "unsupported"),
            ("H7", "Lagos's on-time rate collapsed, shown by a chart whose axis starts at 70%.", "misleading")]


def seed_d9():
    made, b = [], d(9)
    _put(b / "headlines.csv", _csv(["id", "headline"], [(i, h) for i, h, _ in headlines()]), made)
    return _done(b, made)


def da_d9_m1():
    r = Report("Data D9 Mission 1: Headlines the data supports")
    _classify(r, d(9) / "headline-review.csv", {i: v for i, _, v in headlines()}, "verdict", 6, ["supported", "unsupported", "misleading"])
    return r


def da_d9_m2():
    r = Report("Data D9 Mission 2: An insight memo")
    t = _proof(r, d(9) / "insight-memo.md", ["headline", "context", "findings", "recommendation", "next steps"], 250)
    r.check(str(kpis()["deliveries"]) in t.replace(",", ""), "Memo states the total deliveries", "numbers from the data")
    return r


def da_d9_m3():
    r = Report("Data D9 Mission 3: Storyboard for managers (module proof)")
    t = _txt(d(9) / "storyboard.md")
    slides = re.findall(r"(?im)^##\s+slide\b.*$\n(?:(?!^##).*\n?)*", t)
    good = sum(bool(re.search(r"(?im)^message:\s*\S", s)) and bool(re.search(r"(?im)^visual:\s*\S", s)) for s in slides)
    r.check(good >= 6, f"Six or more slides with Message and Visual lines ({good})", "## Slide 1 ... then 'Message:' and 'Visual:' lines")
    return r


# ---------- D10 AI-assisted analysis ----------
def ai_claims():
    k, oo, mo = kpis(), office_ontime(), monthly()
    return [("A1", f"Total revenue was ${k['revenue_usd']:,.2f}.", "correct"),
            ("A2", f"Total revenue was ${k['revenue_usd'] * 1.1:,.2f}.", "incorrect"),
            ("A3", f"The on-time rate for delivered parcels was {k['on_time_rate_pct']}%.", "correct"),
            ("A4", f"Nairobi's on-time rate was {oo['Nairobi']}%.", "correct"),
            ("A5", f"Lagos's on-time rate was {oo['Lagos'] + 9:.1f}%.", "incorrect"),
            ("A6", f"There were {k['returned'] + 12} returned parcels.", "incorrect"),
            ("A7", f"March had {mo['2027-03'][0]} deliveries.", "correct"),
            ("A8", "Heavier parcels caused late deliveries in every office.", "incorrect")]


def seed_d10():
    made, b = [], d(10)
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "ai-claims.csv", _csv(["id", "claim"], [(i, c) for i, c, _ in ai_claims()]), made)
    return _done(b, made)


def da_d10_m1():
    r = Report("Data D10 Mission 1: Checking AI's analysis")
    _classify(r, d(10) / "claim-checks.csv", {i: v for i, _, v in ai_claims()}, "verdict", 7, ["correct", "incorrect"])
    return r


def da_d10_m2():
    r = Report("Data D10 Mission 2: Using AI safely in analysis (module proof)")
    _proof(r, d(10) / "ai-review.md", ["task", "prompts", "what the ai got right", "what it got wrong", "how i checked", "rules for my team"], 300)
    return r


# ---------- Capstone ----------
def seed_cap():
    made, b = [], cap()
    _put(b / "deliveries.csv", _deliv_csv(), made)
    _put(b / "customers.csv", _csv(["customer_id", "name", "segment", "office", "signup_date"], customers()), made)
    _put(b / "drivers.csv", _csv(["driver_id", "name", "office", "vehicle"], drivers()), made)
    _put(b / "brief.md", "# Capstone brief: KFL delivery performance, January to June 2027\n\nKFL's managers ask: how are we performing, where are we late and why, "
         "and what should we change in the second half? Deliver kpis.csv (metric,value), at least three charts in charts/, your script or notebook, "
         "report.md and slides.md (storyboard). Present in 10 minutes to a tutor.\n", made)
    return _done(b, made)


def da_cap_m1():
    r = Report("Data Capstone Mission 1: Analysis and dashboard")
    got = {x.get("metric", "").lower(): x.get("value", "") for x in _rows(r, cap() / "kpis.csv", "write DATA/CAP/kpis.csv (metric,value)")}
    ok = sum(_close(_num(got.get(k)), float(v), 0.051) for k, v in kpis().items())
    r.check(ok == 5, f"KPIs right: {ok}/5", "deliveries, revenue_usd, on_time_rate_pct, avg_rating, returned")
    r.check(len(_pngs(cap() / "charts")) >= 3, "Three or more charts in DATA/CAP/charts/", "PNG files")
    r.check(any(cap().glob("*.py")) or any(cap().glob("*.ipynb")), "Script or notebook saved", "reproducible analysis")
    return r


def da_cap_m2():
    r = Report("Data Capstone Mission 2: Report and presentation")
    t = _proof(r, cap() / "report.md", ["summary", "data and method", "findings", "recommendations", "limitations"], 600)
    r.check(str(kpis()["deliveries"]) in t.replace(",", ""), "Report states total deliveries", "use your KPI values")
    s = _txt(cap() / "slides.md")
    r.check(len(re.findall(r"(?im)^##\s+slide\b", s)) >= 6, "Storyboard has six or more slides", "## Slide 1, ## Slide 2, ...")
    return r


SEEDS = {f"da-d{i}": globals()[f"seed_d{i}"] for i in range(1, 11)}
SEEDS["da-cap"] = seed_cap
CHECKS = {f"da-d{i}-m{m}": globals()[f"da_d{i}_m{m}"] for i in range(1, 10) for m in (1, 2, 3)}
CHECKS.update({"da-d10-m1": da_d10_m1, "da-d10-m2": da_d10_m2, "da-cap-m1": da_cap_m1, "da-cap-m2": da_cap_m2})
