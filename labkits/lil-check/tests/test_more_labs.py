import csv
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import checks, doctor, seeds
from lilcheck.paths import load
from lilcheck.secrets import scan_text


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)
        os.environ.pop("LIL_HOME", None)


class Secrets(unittest.TestCase):
    def test_flags_real_secrets(self):
        for line in ["Recovery key: 123456-123456-123456-123456-123456-123456-123456-123456",
                     "password: Bo2027!x", "token ghp_abcdefghijklmnopqrstuvwxyz0123",
                     "-----BEGIN OPENSSH PRIVATE KEY-----"]:
            self.assertTrue(list(scan_text(line)), line)

    def test_ignores_normal_answers(self):
        for line in ["password_manager: {in_use: yes, product: KeePassXC}", "firewall_on: yes",
                     "SHA-256: " + "a" * 64, "| Password manager | yes | KeePassXC |",
                     "https://example.org/a/very/long/path/that/goes/on/and/on/and/on/forever"]:
            self.assertFalse(list(scan_text(line)), line)


class W01(Base):
    def test_checklist(self):
        seeds.seed_w01()
        p = self.tmp / "W01" / "kfl-laptop-checklist.md"
        ram = (doctor.ram_bytes() or 8 * 1024 ** 3) / 1024 ** 3
        text = p.read_text()
        for line in text.splitlines():
            if line.startswith("| ") and not line.startswith("| Field") and line.endswith("| |"):
                value = f"{ram:.0f} GB" if "RAM" in line else "filled"
                text = text.replace(line, line[:-3] + f"| {value} |")
        p.write_text(text)
        rep = checks.w01_m1()
        self.assertTrue(rep.passed, rep.render())
        p.write_text(text.replace(f"{ram:.0f} GB", "64 GB"))
        self.assertFalse(checks.w01_m1().passed)

    def test_power_note(self):
        (self.tmp / "power-updates-note.txt").write_text(
            "Lock when you walk away.\nSleep for short breaks.\nRestart weekly.\nShut down at night.\nUpdate every Friday.\n")
        self.assertTrue(checks.w01_m2().passed)
        (self.tmp / "power-updates-note.txt").write_text("Lock it.\n")
        self.assertFalse(checks.w01_m2().passed)


class W03(Base):
    def test_research_log(self):
        seeds.seed_w03()
        p = self.tmp / "W03" / "research-log.csv"
        with p.open("a", newline="") as f:
            w = csv.writer(f)
            for i in range(6):
                w.writerow([f"fact {i}", f"https://example.org/{i}", "2027-02-01", "Registry", "primary" if i == 0 else "secondary", ""])
        self.assertTrue(checks.w03_m1().passed, checks.w03_m1().render())

    def test_verdicts(self):
        seeds.seed_w03()
        key = load("w03-claims.json")["messages"]
        sheet = self.tmp / "W03" / "claims-pack" / "verdict-sheet.csv"
        with sheet.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "stop", "investigate", "find", "trace", "verdict"])
            for i, m in enumerate(key):
                verdict = m["verdict"].replace("-", " ") if i else "confirmed"
                w.writerow([m["id"], "a", "b", "c", "d", verdict])
        self.assertTrue(checks.w03_m2().passed, checks.w03_m2().render())
        self.assertEqual(len(list((self.tmp / "W03" / "claims-pack").glob("c*-message.txt"))), len(key))


class W06(Base):
    def test_baseline_and_build_record(self):
        seeds.seed_w06()
        self.assertFalse(checks.w06_m2().passed)
        b = self.tmp / "W06" / "security-baseline.yaml"
        b.write_text(b.read_text().replace('""', "yes"))
        self.assertTrue(checks.w06_m2().passed, checks.w06_m2().render())
        b.write_text(b.read_text() + "\nadmin password: Bo2027!x\n")
        self.assertFalse(checks.w06_m2().passed)

        r = self.tmp / "W06" / "build-record.md"
        t = r.read_text()
        t = t.replace("| Model |  |", "| Model | Dell 3420 |").replace("| Serial number |  |", "| Serial number | ABC123 |")
        t = t.replace("| Operating system and version |  |", "| Operating system and version | Ubuntu 24.04 |")
        t = t.replace("|---|---|---|---|\n\n## 3.", "|---|---|---|---|\n" + "".join(
            f"| App{i} | 1.0 | apt | yes |\n" for i in range(4)) + "\n## 3.", 1)
        t = t.replace("Last restore test (date, result):", "Last restore test (date, result): 2027-02-10, passed")
        r.write_text(t)
        b.write_text(b.read_text().replace("admin password: Bo2027!x", ""))
        rep = checks.w06_final()
        self.assertTrue(rep.passed, rep.render())


if __name__ == "__main__":
    unittest.main()
