import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import soc_data as d, soc_lab as L

RULES = {
    1: "detection:\n  s:\n    Operation: New-InboxRule\n    ForwardTo|contains: '@'\n  f1:\n    ForwardTo|endswith: '@kfl.example'\n  f2:\n    ForwardTo|endswith: '@lawfirm.example'\n  condition: s and not 1 of f*\n",
    2: "detection:\n  s:\n    domain: personal-drive.example\n    method: POST\n  condition: s\n",
    3: "detection:\n  s:\n    CommandLine|contains: 'DisableRealtimeMonitoring $true'\n  condition: s\n",
    4: "detection:\n  s:\n    eventName: RunInstances\n  f:\n    awsRegion: [af-south-1, eu-west-1]\n  condition: s and not f\n",
}
FACTS = {1: "kfl-logistcs.example f.mensah 198.51.100.200 fm.archive@mailbox-free.example a.bangura s.okafor",
         2: "k.boateng personal-drive.example 2.3 GB USB Contracts HR",
         3: "hc-srv01 198.51.100.150 Administrator DisableRealtimeMonitoring AnyDesk Harbour Couriers",
         4: "dev-sandbox eu-north-1 12 203.0.113.250 public repo CHG-2160"}


class Res(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        L.seed_res()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, rel, text):
        p = L.res(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def week(self, w):
        _, key = d.res_queue(w)
        self.w(f"w{w}/triage.csv", "\n".join(["alert_id,verdict,priority,action,reason"] + [
            f"{a},{v},{'P1' if v == 'true_positive' else 'P4'},{'escalate' if v == 'true_positive' else 'close'},reason" for a, v in key.items()]))
        self.w(f"w{w}/shift-log.md", "".join(f"## Day {i}\nwork\nHandover: items\n" for i in range(1, 6)))
        self.w(f"w{w}/incident.md", FACTS[w])
        self.w(f"w{w}/rules/r.yml", f"title: w{w}\nid: 1a2b3c4d-0000-4000-8000-00000000000{w}\nlevel: high\nlogsource: {{product: x}}\n" + RULES[w])

    def test_weeks_and_record(self):
        for w in range(1, 5):
            self.assertFalse(L._res_week(w).passed)
            self.week(w)
            self.assertTrue(L._res_week(w).passed, L._res_week(w).render())
        self.w("record/hours.csv", "date,start_utc,end_utc,hours,activity\n" + "\n".join(f"2028-01-{10 + i},07:00,13:00,6,shift" for i in range(20)))
        self.w("record/residency-record.md", "Simulated KFL SOC residency\n" + "".join(f"## {h}\nx\n" for h in
               ["Overview", "Hours", "Work completed", "Incidents", "Detections", "Supervisor feedback", "Reflection", "Evidence index"]))
        self.assertTrue(L.res_proof().passed, L.res_proof().render())

    def test_week2_rule_needs_post_only(self):
        self.week(2)
        self.w("w2/rules/r.yml", "title: w2\nid: 1a2b3c4d-0000-4000-8000-000000000009\nlevel: high\nlogsource: {product: x}\ndetection:\n  s:\n    domain: personal-drive.example\n  condition: s\n")
        self.assertFalse(L._res_week(2).passed)


if __name__ == "__main__":
    unittest.main()
