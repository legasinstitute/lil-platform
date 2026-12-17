"""Computing Core practice data. Deterministic generators (same seed, same files) so checks can recompute answers."""
import csv
import io
import json
import random
import sqlite3
from datetime import date, datetime, timedelta, timezone

from .paths import load

ROUTES = ["Bo", "Kenema", "Makeni", "Port Loko"]
USERS = ["fkoroma", "akamara", "hconteh", "msesay", "abangura", "ikargbo", "tjalloh", "kturay"]
IPS = [f"192.0.2.{i}" for i in range(10, 40)]  # documentation range, normal clients


# ---------------- week 3: courier logs ----------------
def courier_logs():
    """Return {filename: text}. App logs hold INFO/WARN; monthly error logs hold ERROR lines."""
    spec = load("cc-w03-courier-logs-spec.json")
    rng = random.Random(spec["seed"])
    days = [date(2027, 1, 1) + timedelta(d) for d in range(59)]  # Jan 1 - Feb 28
    app, err = {}, {"2027-01": [], "2027-02": []}
    budget = spec["total_lines"] - 300 - 28 * 4  # leave room for planted lines
    per_day = budget // len(days)
    for day in days:
        lines = []
        for _ in range(per_day):
            t = datetime(day.year, day.month, day.day, rng.randint(6, 21), rng.randint(0, 59), rng.randint(0, 59))
            comp = rng.choice(["api", "sync", "labels", "auth", "db"])
            r = rng.random()
            if r < 0.06:
                msg = {"auth": f"login failed user={rng.choice(USERS)} ip={rng.choice(IPS)}",
                       "api": "upstream error status=502", "sync": "retry exhausted shipment=KFL-%d" % rng.randint(1000, 1999),
                       "labels": "printer offline depot=kissy", "db": "lock timeout ms=%d" % rng.randint(5000, 9000)}[comp]
                err[day.strftime("%Y-%m")].append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} ERROR {comp} {msg}"))
                continue
            if r < 0.18:
                msg = f"slow response ms={rng.randint(1200, 4000)}" if comp == "api" else "queue depth high n=%d" % rng.randint(50, 200)
                lines.append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} WARN {comp} {msg}"))
            else:
                msg = {"api": f"request ok ms={rng.randint(40, 900)}", "sync": "synced n=%d" % rng.randint(1, 40),
                       "labels": "label printed", "auth": f"login ok user={rng.choice(USERS)}", "db": "checkpoint ok"}[comp]
                lines.append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} INFO {comp} {msg}"))
        if day == date(2027, 1, 22):  # planted slowest API responses
            for i, ms in enumerate([9800, 9650, 9420, 9100, 8870]):
                t = datetime(2027, 1, 22, 14, 10 + i, 5)
                lines.append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} WARN api slow response ms={ms}"))
        if day.month == 2:  # nightly sync timeouts 02:00-02:15
            for k in range(4):
                t = datetime(day.year, day.month, day.day, 2, k * 5, 0)
                err["2027-02"].append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} ERROR sync timeout contacting courier.example"))
        app[day] = lines
    for i in range(300):  # Valentine's Day brute force, 13:00-13:59
        t = datetime(2027, 2, 14, 13, i // 5, (i * 12) % 60)
        err["2027-02"].append((t, f"{t:%Y-%m-%dT%H:%M:%SZ} ERROR auth login failed user={rng.choice(USERS)} ip=203.0.113.45"))
    files = {}
    misnamed = dict(zip([date(2027, 1, 9), date(2027, 2, 28), date(2027, 2, 3)], spec["misnamed"]))
    for day, lines in app.items():
        name = misnamed.get(day, f"courier-{day:%Y-%m-%d}.log")
        files[name] = "\n".join(l for _, l in sorted(lines)) + "\n"
    for month, lines in err.items():
        files[f"courier-errors-{month}.log"] = "\n".join(l for _, l in sorted(lines)) + "\n"
    return files


# ---------------- week 7: portal access log ----------------
def portal_log():
    spec = load("cc-w07-portal-log-spec.json")
    rng = random.Random(spec["seed"])
    bf, sc = spec["planted"]["brute_force"], spec["planted"]["scanner"]
    out = []
    paths = ["/", "/track", "/track?id=KFL-1042", "/login", "/static/app.css", "/static/logo.svg", "/account", "/invoices"]
    base = datetime(2027, 2, 14, 6, 0, 0, tzinfo=timezone.utc)
    normal = spec["lines"] - bf["requests"] - sc["distinct_404_paths"] - spec["malformed_lines"]
    for i in range(normal):
        t = base + timedelta(seconds=rng.randint(0, 16 * 3600))
        p = rng.choice(paths)
        method, status = ("POST", rng.choice([200, 200, 200, 401])) if p == "/login" else ("GET", rng.choice([200] * 18 + [304, 404]))
        out.append((t, rng.choice(IPS), method, p, status))
    start = datetime(2027, 2, 14, 14, 2, tzinfo=timezone.utc)
    for i in range(bf["requests"]):
        t = start + timedelta(seconds=i * bf["minutes"] * 60 / bf["requests"])
        if i < bf["login_401"]:
            out.append((t, bf["ip"], "POST", "/login", 401))
        else:
            out.append((t, bf["ip"], "GET", "/", 200))
    sample = sc["sample_paths"]
    for i in range(sc["distinct_404_paths"]):
        t = datetime(2027, 2, 14, 9, 30, tzinfo=timezone.utc) + timedelta(seconds=i * 2)
        p = sample[i] if i < len(sample) else f"/probe/{i:03d}.php"
        out.append((t, sc["ip"], "GET", p, 404))
    out.sort()
    lines = [f'{ip} - - [{t:%d/%b/%Y:%H:%M:%S %z}] "{m} {p} HTTP/1.1" {s} {rng.randint(200, 9000)} "-" "Mozilla/5.0"'
             for t, ip, m, p, s in out]
    for k in range(spec["malformed_lines"]):
        lines.insert(1000 + k * 2500, "### log rotated: malformed line ###")
    return "\n".join(lines) + "\n"


# ---------------- week 7: shipments export ----------------
def shipments_export():
    spec = load("cc-w07-shipments-spec.json")
    rng = random.Random(spec["seed"])
    rows = []
    for i in range(spec["rows"] - spec["planted"]["duplicate_ids"]):
        route = rng.choice(spec["routes_canonical"])
        d = date(2027, 3, 29) + timedelta(rng.randint(0, 6))
        w = round(rng.uniform(5, 2500), 1)
        rows.append({"shipment_id": f"KFL-{20000 + i}", "date": d, "customer": f"customer-{rng.randint(1, 60):02d}",
                     "route": route, "weight": w, "status": rng.choice(["delivered", "in_transit", "at_depot"])})
    p = spec["planted"]
    targets = rng.sample(range(len(rows)), p["missing_weight"] + p["negative_weight"] + p["unknown_route"] + p["bad_date"])
    k = 0
    for _ in range(p["missing_weight"]):
        rows[targets[k]]["weight"] = None; k += 1
    for _ in range(p["negative_weight"]):
        rows[targets[k]]["weight"] = -rows[targets[k]]["weight"]; k += 1
    for name in ["Lungi", "Freetown-Bo?"][:p["unknown_route"]]:
        rows[targets[k]]["route"] = name; k += 1
    for _ in range(p["bad_date"]):
        rows[targets[k]]["date"] = "32/01/2027"; k += 1
    for j in rng.sample(range(len(rows)), p["duplicate_ids"]):
        rows.append(dict(rows[j]))
    rng.shuffle(rows)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(spec["columns"])
    for r in rows:
        route = r["route"]
        if route in spec["route_variants"] and rng.random() < 0.3:
            route = rng.choice(spec["route_variants"][route])
        d = r["date"] if isinstance(r["date"], str) else r["date"].strftime(rng.choice(spec["date_formats"]))
        wt = "" if r["weight"] is None else rng.choice(["{:.1f}", "{:,.1f}", "{:.1f} kg"]).format(r["weight"])
        w.writerow([r["shipment_id"], d, r["customer"], route, wt, r["status"]])
    return "\ufeff" + out.getvalue()


# ---------------- week 7: API samples ----------------
def api_samples():
    spec = load("cc-w07-api-samples-spec.json")
    rng = random.Random(spec["seed"])
    files = {}
    cities = {"Bo": "Bo", "Kenema": "Kenema", "Makeni": "Makeni", "Port Loko": "Port Loko"}
    for n in range(1001, 1099):
        if len(files) >= spec["count"] - len(spec["errors"]):
            break
        route = rng.choice(ROUTES)
        t = datetime(2027, 4, 3, 8, tzinfo=timezone.utc) + timedelta(hours=rng.randint(0, 60))
        events, statuses = [], ["created", "picked_up", "in_transit", "at_depot", "out_for_delivery", "delivered"]
        for s in statuses[: rng.randint(3, 6)]:
            city = "Freetown" if s in ("created", "picked_up") else cities[route]
            events.append({"time": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": s, "location": {"city": city, "depot": city.lower()}})
            t += timedelta(hours=rng.randint(2, 14))
        files[f"track-KFL-{n}.json"] = json.dumps({"shipment": {"id": f"KFL-{n}", "route": route, "events": events}}, indent=1)
    for e in spec["errors"]:
        files[e["file"]] = json.dumps(e["body"])
    return files


# ---------------- week 8: flat shipments and the reference database ----------------
def flat_shipments():
    spec = load("cc-w08-flat-shipments-spec.json")
    rng = random.Random(spec["seed"])
    customers = [{"name": f"{rng.choice(['Sierra', 'Kissy', 'Lumley', 'Bo', 'Makeni', 'Waterloo', 'Lungi', 'Kono'])} "
                          f"{rng.choice(['Cement', 'Traders', 'Hardware', 'Agro', 'Builders', 'Stores', 'Foods', 'Motors'])} {i:02d}",
                  "city": rng.choice(["Freetown", "Bo", "Kenema", "Makeni"]), "phone": "+232 00 000 %03d" % i}
                 for i in range(1, spec["customers"] + 1)]
    routes = spec["routes"]
    rows = []
    for i in range(spec["rows"]):
        c, r = rng.choice(customers), rng.choice(routes)
        d = date(2027, 2, 1) + timedelta(rng.randint(0, 88))
        w = round(rng.uniform(20, 2400), 1)
        fee = int(200 + w * 1.4 + r["distance_km"] * 2)
        status = rng.choice(["delivered"] * 7 + ["in_transit", "at_depot", "exception"])
        pays = []
        x = rng.random()
        if x < 0.65:
            pays = [(d + timedelta(rng.randint(1, 40)), fee)]
        elif x < 0.8:
            half = fee // 2
            pays = [(d + timedelta(rng.randint(1, 20)), half), (d + timedelta(rng.randint(21, 50)), fee - half)]
        elif x < 0.85:
            pays = [(d + timedelta(rng.randint(1, 30)), int(fee * 0.6))]
        base = [f"KFL-{30000 + i}", d.isoformat(), c["name"], c["city"], c["phone"], r["name"], r["distance_km"], w, fee, status]
        if not pays:
            rows.append(base + ["", ""])
        for pd, amt in pays:
            rows.append(base + [pd.isoformat(), amt])
    out = io.StringIO()
    wr = csv.writer(out)
    wr.writerow(spec["columns"])
    wr.writerows(rows)
    return out.getvalue()


def reference_db(path):
    """Build the normalised reference kfl.db from the flat file (used by checks and the capstone)."""
    rows = list(csv.DictReader(io.StringIO(flat_shipments())))
    con = sqlite3.connect(path)
    con.executescript("""
    PRAGMA foreign_keys = ON;
    CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, city TEXT, phone TEXT);
    CREATE TABLE routes (route_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, distance_km INTEGER CHECK (distance_km > 0));
    CREATE TABLE shipments (shipment_id TEXT PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
      route_id INTEGER NOT NULL REFERENCES routes(route_id), shipped_on DATE NOT NULL, weight_kg REAL CHECK (weight_kg > 0),
      fee INTEGER CHECK (fee >= 0), status TEXT);
    CREATE TABLE payments (payment_id INTEGER PRIMARY KEY, shipment_id TEXT NOT NULL REFERENCES shipments(shipment_id),
      paid_on DATE NOT NULL, amount INTEGER CHECK (amount > 0));
    """)
    cust, rts, seen = {}, {}, set()
    for r in rows:
        if r["customer_name"] not in cust:
            cust[r["customer_name"]] = len(cust) + 1
            con.execute("INSERT INTO customers VALUES (?,?,?,?)", (cust[r["customer_name"]], r["customer_name"], r["customer_city"], r["customer_phone"]))
        if r["route"] not in rts:
            rts[r["route"]] = len(rts) + 1
            con.execute("INSERT INTO routes VALUES (?,?,?)", (rts[r["route"]], r["route"], int(r["distance_km"])))
        if r["shipment_id"] not in seen:
            seen.add(r["shipment_id"])
            con.execute("INSERT INTO shipments VALUES (?,?,?,?,?,?,?)", (r["shipment_id"], cust[r["customer_name"]], rts[r["route"]],
                        r["shipped_on"], float(r["weight_kg"]), int(r["fee"]), r["status"]))
        if r["paid_on"]:
            con.execute("INSERT INTO payments (shipment_id, paid_on, amount) VALUES (?,?,?)", (r["shipment_id"], r["paid_on"], int(r["amount_paid"])))
    con.commit()
    con.close()
