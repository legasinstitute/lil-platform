import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import soc_data, soc_lab


class SOC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(cls.tmp)
        soc_lab.seed_s1()
        soc_lab.seed_s2()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def write(self, rel, text):
        p = soc_lab.soc(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def test_deterministic(self):
        self.assertEqual(soc_data.lagos_dc(), soc_data.lagos_dc())
        self.assertEqual(soc_data.nbo_auth(), soc_data.nbo_auth())

    def test_planted_facts_present(self):
        dc = soc_lab.soc("S1", "m1", "lagos-dc.jsonl").read_text()
        self.assertIn('"EventID":1102', dc)
        self.assertEqual(dc.count('"SubStatus":"0xC0000064"'), 1340)
        acc = soc_lab.soc("S1", "m4", "portal", "access.log").read_text()
        self.assertIn('xff="198.51.100.140"', acc)
        conn = soc_lab.soc("S2", "zeek", "conn.log").read_text()
        self.assertIn('"orig_bytes":1900000000', conn)

    def test_good_notes_pass_and_bad_fail(self):
        self.write("S1/m1/timeline.md", "01:24:51 LOS-DC01 4624 t.adeyemi from 198.51.100.23\n01:27:40 LOS-FS01 4720 svc-backup2\n01:28:05 4732\n01:33:18 1102")
        self.assertTrue(soc_lab.s1_m1().passed, soc_lab.s1_m1().render())
        self.write("S1/m4/findings.md", "Yes, breached. 198.51.100.140 uploaded invoice-scan.php at 22:41 and read .env. Block 10.40.0.5.")
        self.assertFalse(soc_lab.s1_m4().passed)
        self.write("S2/network-investigation-note.md", "# Summary\nhigh confidence\n# Timeline\n# Indicators\ncloudsync-cdn.example\nCHG-1042\n# Recommendations\n")
        self.assertTrue(soc_lab.CHECKS["soc-s2-proof"]().passed)

    def test_duckdb_answers_if_available(self):
        try:
            import duckdb  # noqa: F401
        except ImportError:
            self.skipTest("duckdb not installed")
        qs = {n: "SELECT 1" for n in range(1, 9)}
        qs[3] = "SELECT user FROM read_csv_auto('m6/vpn.csv') v JOIN read_csv_auto('m6/indicators.csv') i ON v.src_ip = i.ip WHERE outcome = 'success'"
        qs[8] = "SELECT min(ts) FROM read_csv_auto('m6/vpn.csv') WHERE src_ip IN ('198.51.100.23') UNION ALL SELECT '2027-05-01'"
        self.write("S1/m6/answers.sql", "".join(f"-- Q{n}\n{q};\n" for n, q in qs.items()))
        self.assertTrue(soc_lab.s1_m6().passed, soc_lab.s1_m6().render())


if __name__ == "__main__":
    unittest.main()
