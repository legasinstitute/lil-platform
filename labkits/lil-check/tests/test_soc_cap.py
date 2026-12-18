import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import soc_data as d, soc_lab as L

TL = """utc_time,host,source,event,attack
2027-11-03 01:12:44,nbo-portal01,web,upload of invoice-scan.php from 203.0.113.66,T1190
2027-11-03 01:13:10,nbo-portal01,web,web shell invoice-scan.php?c=id,T1505.003
2027-11-03 01:14:02,nbo-portal01,process,cat .env (AWS key),T1552.001
2027-11-03 01:20:31,nbo-portal01,process,sudo find shell escape to root,T1548.003
2027-11-03 01:22:05,nbo-portal01,process,read deploy id_ed25519,T1552.004
2027-11-03 01:25:40,nbo-db01,auth,deploy publickey logon from portal,T1021.004
2027-11-03 01:31:12,nbo-db01,process,pg_dump customers,T1005
2027-11-03 01:38:03,nbo-db01,dns,TXT tunnel to kfl-cdn-sync.test,T1048.003
2027-11-03 02:40:15,aws,cloudtrail,ListBuckets by portal-backup,T1078.004
2027-11-03 02:41:02,aws,cloudtrail,GetObject kfl-nbo-backups x14,T1530
2027-11-03 02:55:30,aws,cloudtrail,CreateAccessKey portal-backup,T1098.001
2027-11-03 03:05:00,nbo-portal01,process,cron curl | sh,T1053.003
2027-11-03 03:10:05,nbo-web02,auth,deploy logon to nbo-web02,T1021.004
"""
RULES = {
    "sudo_find.yml": "detection:\n  s:\n    Image|endswith: '/sudo'\n    CommandLine|contains|all: ['find', '-exec /bin/sh']\n  condition: s\n",
    "pgdump.yml": "detection:\n  s:\n    CommandLine|startswith: 'pg_dump'\n  f:\n    User: postgres\n  condition: s and not f\n",
    "cron.yml": "detection:\n  s:\n    CommandLine|contains|all: ['crontab', '| sh']\n  condition: s\n",
    "dns.yml": "detection:\n  s:\n    qtype_name: TXT\n    query|contains: '.d.'\n  condition: s\n",
    "key.yml": "detection:\n  s:\n    eventName: CreateAccessKey\n    sourceIPAddress: '203.0.113.66'\n  condition: s\n",
}


def rule(name, det):
    return f"title: {name}\nid: 6f1c2b3a-0000-4000-8000-{abs(hash(name)) % 10**12:012d}\nlevel: high\nlogsource: {{product: linux}}\n{det}"


class Cap(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        L.seed_cap()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, rel, text):
        p = L.cap(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_m1(self):
        _, key = d.cap_alerts()
        rows = ["alert_id,verdict,priority,action,reason"] + [f"{a},{v},{'P1' if v == 'true_positive' else 'P4'},{'escalate' if v == 'true_positive' else 'close'},reason given" for a, v in key.items()]
        self.w("m1/triage.csv", "\n".join(rows))
        self.w("m1/incident-declaration.md", "".join(f"## {h}\nSEV-1\n" for h in ["Summary", "Severity", "Impact", "Initial scope", "Roles", "Next actions"]))
        self.assertTrue(L.cap_m1().passed, L.cap_m1().render())

    def test_m2(self):
        self.w("m2/timeline.csv", TL)
        sc = ["type,value,evidence"] + [f"{k},{v},seen in the evidence" for k in ("hosts", "accounts", "ips", "domains") for v in d.CAP_SCOPE[k]]
        self.w("m2/scope.csv", "\n".join(sc))
        self.assertTrue(L.cap_m2().passed, L.cap_m2().render())
        self.w("m2/scope.csv", "\n".join(sc + ["hosts,nbo-jump01,admin logons"]))
        self.assertFalse(L.cap_m2().passed)

    def test_m3_m4_m5_proof(self):
        for n, det in RULES.items():
            self.w(f"rules/{n}", rule(n, det))
        self.w("m3/hunt.md", "Hypothesis: the attacker reused the deploy key. Found nbo-web02 cron.")
        self.assertTrue(L.cap_m3().passed, L.cap_m3().render())
        self.w("rules/noisy.yml", rule("noisy", "detection:\n  s:\n    Image|endswith: '/sudo'\n  condition: s\n"))
        self.assertFalse(L.cap_m3().passed)
        (L.cap("rules", "noisy.yml")).unlink()
        _, s3 = d.cap_data()
        body = " ".join(["w"] * 1500)
        rep = "".join(f"## {h}\n{body if h == 'Timeline' else 'x'}\n" for h in
                      ["Executive summary", "Timeline", "Scope", "Root cause", "Impact", "Detections", "Actions taken", "Recommendations", "Lessons learned"])
        rep += f"{s3 / 1e9:.2f} GB of customer backups; data protection notification. T1190 T1505.003 T1548.003 T1021.004 T1005 T1048.003 T1530 T1098.001\n"
        self.w("report/final-report.md", rep)
        self.w("report/briefing.md", "".join(f"## {h}\nplain words\n" for h in ["Situation", "Impact", "What we have done", "Decisions needed", "Next steps"]))
        self.assertTrue(L.cap_m4().passed, L.cap_m4().render())
        self.w("m2/timeline.csv", TL)
        self.assertTrue(L.cap_proof().passed, L.cap_proof().render())
        qs = "\n".join(f"- Why did you decide {i}?\n  Answer with evidence " + "w " * 50 for i in range(12))
        self.w("defence/defence-prep.md", "Run of show: 20 minutes\n" + qs)
        self.assertTrue(L.cap_m5().passed, L.cap_m5().render())


if __name__ == "__main__":
    unittest.main()
