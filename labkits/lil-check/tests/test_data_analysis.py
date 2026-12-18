import os
import shutil
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from lilcheck import data_analysis as D


def png():
    raw = b"\x00\x00\x00\x00"
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def doc(heads, words=420, extra=""):
    per = words // len(heads) // 6 + 2
    return extra + "".join(f"## {h}\n" + "This section is clear and specific. " * per + "\n" for h in heads)


class DA(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in D.SEEDS.values():
            s()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, base, name, data):
        p = base / name
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.write_bytes if isinstance(data, bytes) else p.write_text)(data)

    def ok(self, fn):
        r = fn()
        self.assertTrue(r.passed, r.render())

    def qa(self, d):
        return "question,answer\n" + "".join(f"{k},{v}\n" for k, v in d.items())

    def test_d1_d4(self):
        self.w(D.d(1), "question-types.csv", "id,type\n" + "".join(f"{i},{v}\n" for i, _, v in D.QTYPES)); self.ok(D.da_d1_m1)
        self.w(D.d(1), "column-types.csv", "column,type\n" + "".join(f"{c},{t}\n" for c, t in D.COLTYPES)); self.ok(D.da_d1_m2)
        self.w(D.d(1), "analysis-plan.md", doc(["Question", "Stakeholders", "Data", "Metrics", "Method", "Risks"])); self.ok(D.da_d1_m3)
        self.w(D.d(2), "answers.csv", self.qa(D.d2_answers())); self.ok(D.da_d2_m1)
        om = D.office_month()
        self.w(D.d(2), "pivot.csv", "office,1,2,3,4,5,6\n" + "".join(o + "," + ",".join(str(om[(o, m)]) for m in range(1, 7)) + "\n" for o in D.OFFICES)); self.ok(D.da_d2_m2)
        self.w(D.d(2), "spreadsheet-report.md", doc(["Summary", "Method", "On-time by office", "Recommendation"], extra=" ".join(f"{v:.1f}" for v in D.office_ontime().values()) + "\n")); self.ok(D.da_d2_m3)
        for g in D.SQL.values():
            for q, s in g:
                self.w(D.d(3), f"{q}.sql", s + ";\n")
        self.ok(D.da_d3_m1); self.ok(D.da_d3_m2)
        self.w(D.d(3), "sql-notes.md", doc(["Questions answered", "Findings", "Query explanations"], 260)); self.ok(D.da_d3_m3)
        self.w(D.d(4), "cardinality.csv", "id,cardinality\n" + "".join(f"{i},{v}\n" for i, _, v in D.CARD)); self.ok(D.da_d4_m1)
        self.w(D.d(4), "schema.sql", """PRAGMA foreign_keys = ON;
CREATE TABLE customers (customer_id TEXT PRIMARY KEY, customer_name TEXT, customer_city TEXT);
CREATE TABLE products (product_id TEXT PRIMARY KEY, product_name TEXT, unit_price REAL);
CREATE TABLE orders (order_id TEXT PRIMARY KEY, order_date TEXT, customer_id TEXT REFERENCES customers(customer_id));
CREATE TABLE order_items (order_id TEXT REFERENCES orders(order_id), product_id TEXT REFERENCES products(product_id), quantity INTEGER, PRIMARY KEY (order_id, product_id));
"""); self.ok(D.da_d4_m2)
        self.w(D.d(4), "erd.md", "```mermaid\nerDiagram\n  CUSTOMER ||--o{ ORDER : places\n  ORDER ||--|{ ORDER_ITEM : contains\n  PRODUCT ||--o{ ORDER_ITEM : in\n```\n")
        self.w(D.d(4), "data-model.md", doc(["Entities", "Keys", "Relationships", "Constraints", "Decisions"], 320)); self.ok(D.da_d4_m3)

    def test_d5_d7(self):
        self.w(D.d(5), "office_summary.csv", "office,deliveries,total_fee,avg_rating\n" + "".join(f"{o},{n},{f},{a}\n" for o, (n, f, a) in D.office_summary().items()))
        self.w(D.d(5), "analysis.py", "import pandas\n"); self.ok(D.da_d5_m1)
        self.w(D.d(5), "driver_performance.csv", "driver_id,name,deliveries,on_time_rate\n" + "".join(f"{i},{n},{c},{t}\n" for i, (n, c, t) in D.driver_perf().items())); self.ok(D.da_d5_m2)
        self.w(D.d(5), "monthly_trend.csv", "month,deliveries,revenue\n" + "".join(f"{k},{n},{v}\n" for k, (n, v) in D.monthly().items()))
        self.w(D.d(5), "README.md", doc(["Purpose", "How to run", "Inputs", "Outputs"], 160)); self.ok(D.da_d5_m3)
        self.w(D.d(6), "profile-answers.csv", self.qa(D.profile_answers())); self.ok(D.da_d6_m1)
        orig = {r[0]: r for r in D.deliveries()}
        self.w(D.d(6), "deliveries-clean.csv", D._csv(D.DHEAD, [orig[i] for i in D.clean_expected()])); self.ok(D.da_d6_m2)
        self.w(D.d(6), "cleaning-log.md", doc(["Source", "Problems found", "Rules applied", "Rows removed", "Checks"], 260))
        self.w(D.d(6), "data-dictionary.csv", "column,type,description,allowed_values\n" + "".join(f"{c},text,The {c} of the delivery record,any\n" for c in D.DHEAD)); self.ok(D.da_d6_m3)
        self.w(D.d(7), "descriptive-answers.csv", self.qa(D.desc_answers())); self.ok(D.da_d7_m1)
        self.w(D.d(7), "ab-answers.csv", self.qa(D.ab_answers())); self.ok(D.da_d7_m2)
        self.w(D.d(7), "stats-report.md", doc(["Question", "Data", "Method", "Results", "Limitations", "Recommendation"], extra=f"r = {D.corr():.3f}; correlation is not causation.\n")); self.ok(D.da_d7_m3)

    def test_d8_cap(self):
        self.w(D.d(8), "chart-choices.csv", "id,chart\n" + "".join(f"{i},{v}\n" for i, _, v in D.CHARTQ)); self.ok(D.da_d8_m1)
        for n in range(4):
            self.w(D.d(8), f"charts/c{n}.png", png())
        self.w(D.d(8), "charts.md", "".join(f"- c{n}.png: question and insight\n" for n in range(4))); self.ok(D.da_d8_m2)
        k = D.kpis()
        self.w(D.d(8), "dashboard/dashboard.png", png())
        self.w(D.d(8), "dashboard/dashboard-spec.md", doc(["Audience", "Questions", "KPIs", "Charts", "Data source", "Refresh"], 260, f"{k['deliveries']} deliveries, {k['on_time_rate_pct']:.1f}% on time\n")); self.ok(D.da_d8_m3)
        self.w(D.d(9), "headline-review.csv", "id,verdict\n" + "".join(f"{i},{v}\n" for i, _, v in D.headlines())); self.ok(D.da_d9_m1)
        self.w(D.d(9), "insight-memo.md", doc(["Headline", "Context", "Findings", "Recommendation", "Next steps"], 300, f"{k['deliveries']} deliveries\n")); self.ok(D.da_d9_m2)
        self.w(D.d(9), "storyboard.md", "".join(f"## Slide {n}\nMessage: point {n}\nVisual: chart {n}\n\n" for n in range(1, 7))); self.ok(D.da_d9_m3)
        self.w(D.d(10), "claim-checks.csv", "id,verdict\n" + "".join(f"{i},{v}\n" for i, _, v in D.ai_claims())); self.ok(D.da_d10_m1)
        self.w(D.d(10), "ai-review.md", doc(["Task", "Prompts", "What the AI got right", "What it got wrong", "How I checked", "Rules for my team"], 400)); self.ok(D.da_d10_m2)
        self.w(D.cap(), "kpis.csv", "metric,value\n" + "".join(f"{a},{b}\n" for a, b in k.items()))
        for n in range(3):
            self.w(D.cap(), f"charts/c{n}.png", png())
        self.w(D.cap(), "analysis.py", "import pandas\n"); self.ok(D.da_cap_m1)
        self.w(D.cap(), "report.md", doc(["Summary", "Data and method", "Findings", "Recommendations", "Limitations"], 700, f"{k['deliveries']} deliveries\n"))
        self.w(D.cap(), "slides.md", "".join(f"## Slide {n}\n" for n in range(1, 7))); self.ok(D.da_cap_m2)

    def test_messy_has_problems(self):
        p = D.profile_answers()
        self.assertGreater(p["q2"], 0)
        self.assertGreater(p["q5"], 0)

    def test_empty_fails(self):
        shutil.rmtree(self.tmp / "DATA")
        for name, fn in D.CHECKS.items():
            self.assertFalse(fn().passed, name)
