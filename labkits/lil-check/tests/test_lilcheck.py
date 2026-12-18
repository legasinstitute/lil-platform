import csv
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import checks, doctor, seeds
from lilcheck.paths import load


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)
        os.environ.pop("LIL_HOME", None)


class W02(Base):
    def solve(self):
        seeds.seed_w02()
        spec = load("w02-downloads-mess.json")
        mess = self.tmp / "W02" / "Downloads-mess"
        kfl = self.tmp / "W02" / "KFL"
        folder = {"invoice": "Invoices", "delivery-note": "Delivery-notes", "price-list": "Price-lists", "photo": "Photos"}
        for f in folder.values():
            (kfl / f).mkdir(parents=True, exist_ok=True)
        (kfl / "To-check").mkdir()
        for i, e in enumerate(spec["files"]):
            src = mess / e["name"]
            if "dup_of" in e:
                src.unlink()
            elif e.get("trap") or not e.get("date"):
                src.rename(kfl / "To-check" / e["name"])
            else:
                ext = e["name"].rsplit(".", 1)[1].lower()
                src.rename(kfl / folder[e["kind"]] / f"{e['date']}_{e['kind']}_{e['who']}-{i}.{ext}")
        (kfl / "2027-01-14_naming-rule_kfl.txt").write_text("Date first.\nLowercase.\n")

    def test_solved_lab_passes(self):
        self.solve()
        rep = checks.w02_m1()
        self.assertTrue(rep.passed, rep.render())

    def test_duplicates_are_identical_and_others_differ(self):
        seeds.seed_w02()
        mess = self.tmp / "W02" / "Downloads-mess"
        spec = load("w02-downloads-mess.json")
        for e in spec["files"]:
            if "dup_of" in e:
                self.assertEqual((mess / e["name"]).read_bytes(), (mess / e["dup_of"]).read_bytes())
        originals = [(mess / e["name"]).read_bytes() for e in spec["files"] if "dup_of" not in e]
        self.assertEqual(len(originals), len(set(originals)))

    def test_bad_name_fails(self):
        self.solve()
        inv = next((self.tmp / "W02" / "KFL" / "Invoices").iterdir())
        inv.rename(inv.with_name("Invoice FINAL.pdf"))
        self.assertFalse(checks.w02_m1().passed)

    def test_seed_does_not_overwrite(self):
        seeds.seed_w02()
        self.assertIn("already has files", seeds.seed_w02())

    def test_reset_keeps_old_work(self):
        self.solve()
        seeds.reset("w02")
        self.assertTrue((self.tmp / "W02-old" / "KFL").is_dir())


class W05(Base):
    def write_summary(self, fudge=0):
        (self.tmp / "W05").mkdir(parents=True, exist_ok=True)
        with (self.tmp / "W05" / "summary.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Route", "Deliveries", "Revenue", "Fuel", "Profit"])
            for route, a in checks.w05_answers().items():
                w.writerow([route, a["deliveries"], f"Le {a['revenue'] + fudge:,}", a["fuel"], a["profit"]])

    def test_correct_summary_passes(self):
        self.write_summary()
        rep = checks.w05_m3()
        self.assertTrue(rep.passed, rep.render())

    def test_wrong_revenue_fails(self):
        self.write_summary(fudge=9850)
        self.assertFalse(checks.w05_m3().passed)

    def test_kenema_weakest_and_still_profitable_at_plus_15(self):
        a = checks.w05_answers()
        self.assertEqual(min(a, key=lambda k: a[k]["profit"]), "Kenema")
        self.assertGreater(a["Kenema"]["revenue"] - a["Kenema"]["fuel"] * 1.15, 0)

    def test_csv_has_planted_faults(self):
        seeds.seed_w05()
        text = (self.tmp / "W05" / "kfl-deliveries-2027-01.csv").read_text()
        self.assertIn("Jan 19th", text)
        self.assertIn('"Le ', text)
        lines = text.splitlines()
        self.assertEqual(sum(1 for l in lines if not l.strip()), 1)
        rows = [l for l in lines if l.strip()]
        self.assertEqual(len(rows), 1 + 186)


class Doctor(Base):
    def test_runs(self):
        self.tmp.mkdir(exist_ok=True)
        rep = doctor.run()
        self.assertIn("LIL Workstation doctor", rep.render())


if __name__ == "__main__":
    unittest.main()


class CLI(Base):
    def test_check_by_name_and_unknown(self):
        import contextlib
        import io as _io
        from lilcheck.cli import main
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(main(["w02-m1"]), 1)        # not seeded yet: fails cleanly
            self.assertEqual(main(["os-w09-m9"]), 0)     # unknown lab: notice, no crash
            self.assertEqual(main(["seed", "os-w01"]), 0)
            self.assertEqual(main(["os-w01-m1"]), 1)
        self.assertIn("not in this Lab Kit version", buf.getvalue())


class SetupCheck(Base):
    def test_every_course_runs_and_unknown_course_fails(self):
        from lilcheck.setup_check import run
        from lilcheck.paths import load
        for course in load("tools.json")["courses"]:
            self.assertIn("Setup check", run(course).render())
        self.assertFalse(run("not-a-course").passed)
