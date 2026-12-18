import json
import tempfile
import unittest
from pathlib import Path

from lilcheck import sigma

OFFICE = r"""
title: Office spawns interpreter
id: 7b1f6c2e-0d4a-4e8b-9a51-2f3c8d9e1a10
level: high
logsource: {product: windows, category: process_creation}
detection:
  selection_parent:
    ParentImage|endswith: ['\WINWORD.EXE', '\EXCEL.EXE']
  selection_child:
    Image|endswith: ['\cmd.exe', '\powershell.exe']
  filter_it:
    CommandLine|contains|all: ['-File', 'C:\Program Files\KFL\']
  condition: all of selection_* and not filter_it
"""


class Sigma(unittest.TestCase):
    def test_office_rule(self):
        ev = [
            {"ParentImage": r"C:\Program Files\Microsoft Office\EXCEL.EXE", "Image": r"C:\Windows\System32\cmd.exe", "CommandLine": "cmd /c powershell -enc x"},
            {"ParentImage": r"C:\Windows\explorer.exe", "Image": r"C:\Windows\System32\cmd.exe"},
            {"ParentImage": r"C:\x\excel.exe", "Image": r"C:\x\POWERSHELL.EXE", "CommandLine": r"powershell -File C:\Program Files\KFL\a.ps1"},
        ]
        self.assertEqual(sigma.run_rule(OFFICE, ev), [True, False, False])

    def test_modifiers_and_conditions(self):
        rule = """
detection:
  a: {EventID: [4625, 4771]}
  b: {IpAddress|cidr: '198.51.100.0/24'}
  c: {TargetUserName|re: '^svc-'}
  d: {CommandLine|base64offset|contains: 'IEX'}
  condition: (a and b) or 1 of c* or d
"""
        import base64
        enc = base64.b64encode(b"x IEX (New-Object)").decode()
        ev = [{"EventID": 4625, "IpAddress": "198.51.100.23"}, {"EventID": 4625, "IpAddress": "192.0.2.1"},
              {"TargetUserName": "svc-backup"}, {"CommandLine": f"powershell -enc {enc}"}]
        self.assertEqual(sigma.run_rule(rule, ev), [True, False, True, True])

    def test_errors_are_clear(self):
        with self.assertRaises(sigma.SigmaError):
            sigma.run_rule("detection: {a: {X|nosuch: 1}, condition: a}", [{"X": 1}])
        with self.assertRaises(sigma.SigmaError):
            sigma.run_rule("detection: {a: {X: 1}, condition: a and b}", [{"X": 1}])

    def test_report(self):
        d = Path(tempfile.mkdtemp())
        (d / "r.yml").write_text(OFFICE)
        (d / "p.jsonl").write_text(json.dumps({"ParentImage": r"C:\o\WINWORD.EXE", "Image": r"C:\w\cmd.exe"}) + "\n")
        (d / "n.jsonl").write_text(json.dumps({"ParentImage": r"C:\o\chrome.exe", "Image": r"C:\w\cmd.exe"}) + "\n")
        lines, ok = sigma.test(d / "r.yml", d / "p.jsonl", d / "n.jsonl")
        self.assertTrue(ok, "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
