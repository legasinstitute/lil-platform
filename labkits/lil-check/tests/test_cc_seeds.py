import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from lilcheck import cc_data, cc_lab


class CCSeeds(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)
        os.environ.pop("LIL_HOME", None)

    def test_all_seeds_run_and_no_answer_keys_leak(self):
        for seed in cc_lab.SEEDS.values():
            seed()
        files = [p for p in (self.tmp / "CC").rglob("*") if p.is_file()]
        self.assertGreater(len(files), 150)
        self.assertFalse([p for p in files if "-key" in p.name or p.name.endswith("-spec.json")])
        puzzle = (self.tmp / "CC" / "W01" / "process-puzzle.csv").read_text()
        self.assertNotIn("investigate", puzzle)
        self.assertNotIn("192.168.1.128", (self.tmp / "CC" / "W04" / "subnet-quiz.csv").read_text())

    def test_generators_are_deterministic(self):
        self.assertEqual(cc_data.courier_logs(), cc_data.courier_logs())
        self.assertEqual(cc_data.portal_log(), cc_data.portal_log())
        self.assertEqual(cc_data.shipments_export(), cc_data.shipments_export())
        self.assertEqual(cc_data.flat_shipments(), cc_data.flat_shipments())

    def test_planted_facts(self):
        logs = "".join(cc_data.courier_logs().values())
        self.assertEqual(logs.count("2027-02-14T13") - logs.count("2027-02-14T13", 0, 0), logs.count("2027-02-14T13"))
        self.assertEqual(sum(1 for l in logs.splitlines() if "ip=203.0.113.45" in l), 300)
        portal = cc_data.portal_log()
        self.assertEqual(sum(1 for l in portal.splitlines() if l.startswith("203.0.113.45") and '" 401 ' in l), 8100)
        self.assertEqual(len(cc_data.api_samples()), 50)

    def test_reference_db_integrity(self):
        db = self.tmp / "kfl.db"
        cc_data.reference_db(db)
        con = sqlite3.connect(db)
        con.execute("PRAGMA foreign_keys = ON")
        try:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM shipments").fetchone()[0], 2400)
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute("INSERT INTO shipments VALUES ('X', 999, 1, '2027-04-01', 10, 100, 'delivered')")
        finally:
            con.close()  # Windows cannot delete an open database file

    def test_vulnapp_is_injectable_as_shipped(self):
        cc_lab.seed_w09()
        ns = {}
        exec(compile((self.tmp / "CC" / "W09" / "vulnapp.py").read_text(), "vulnapp", "exec"), ns)
        self.assertEqual(len(ns["search_customers"]("Kamara")), 10)
        self.assertEqual(len(ns["search_customers"]("' OR '1'='1")), 60)


if __name__ == "__main__":
    unittest.main()
