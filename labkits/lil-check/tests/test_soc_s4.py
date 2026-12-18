import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from lilcheck import soc_data as d, soc_lab as L

TIMELINE = """utc_time,host,source,event,attack
2027-08-10 02:11:03,vpn-fna,vpn,first MFA push prompt for m.kamara from 185.220.101.44,T1621
2027-08-10 02:24:40,vpn-fna,vpn,MFA push approved by m.kamara,T1621
2027-08-10 02:25:02,vpn-fna,vpn,VPN session start 10.20.8.55,T1133
2027-08-10 02:31:12,FNA-FIN-02,security,4624 RDP logon type 10 m.kamara,T1021.001
2027-08-10 02:35:50,FNA-FIN-02,sysmon,whoami /all and net group discovery,T1087.002
2027-08-10 02:41:07,FNA-FIN-02,sysmon,rundll32 comsvcs MiniDump of lsass,T1003.001
2027-08-10 02:58:22,FNA-FS01,security,svc-backup network logon from FNA-FIN-02,T1078.002
2027-08-10 03:02:10,FNA-FS01,sysmon,rclone copy D:\\Finance,T1567.002
2027-08-10 03:02:14,FNA-FS01,zeek,upload to 203.0.113.140:443 starts,T1048
2027-08-10 03:51:40,FNA-APP01,security,svc-backup logon to FNA-APP01,T1021.002
2027-08-10 03:53:02,FNA-APP01,sysmon,vssadmin delete shadows (blocked),T1490
2027-08-10 03:54:30,FNA-APP01,sysmon,kfl-lock.exe dropped,T1486
2027-08-10 04:10:15,vpn-fna,vpn,VPN session end,T1133
"""


class S4(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        L.seed_s4()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, rel, text):
        p = L.soc("S4", *rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_triage(self):
        self.assertFalse(L.s4_m1().passed)
        _, key = d.s4_alerts()
        rows = ["alert_id,verdict,priority,action,reason"]
        for a, v in key.items():
            tp = v == "true_positive"
            rows.append(f"{a},{v},{'P1' if tp else 'P4'},{'escalate to incident' if tp else 'close'},evidence checked against context files")
        self.w("m1/triage.csv", "\n".join(rows))
        self.assertTrue(L.s4_m1().passed, L.s4_m1().render())
        self.w("m1/triage.csv", "\n".join(rows).replace("true_positive,P1,escalate to incident", "false_positive,P4,close"))
        self.assertFalse(L.s4_m1().passed)

    def test_declaration_scope(self):
        self.w("m2/incident-declaration.md", "# Summary\nx\n## Severity\nSEV-1\n## Impact\nx\n## Initial scope\nx\n## Roles\nx\n## Next actions\nx\n")
        self.w("m2/stakeholder-update.md", "## What happened\nx\n## What we are doing\nx\n## What we need from you\nx\n## Next update\n10:00\n")
        self.assertTrue(L.s4_m2().passed, L.s4_m2().render())
        sc = ["type,value,evidence"] + [f"{k},{v},seen in the incident logs" for k in ("hosts", "accounts", "ips") for v in d.S4_SCOPE[k]]
        self.w("m3/scope.csv", "\n".join(sc))
        self.w("m3/containment.md", "## Containment\nDisable m.kamara and svc-backup, isolate hosts, block 185.220.101.44\n## Evidence preservation\nmemory image first\n"
                                    "## Eradication\nreset passwords, rotate krbtgt twice\n## Recovery\nx\n")
        self.assertTrue(L.s4_m3().passed, L.s4_m3().render())
        self.w("m3/scope.csv", "\n".join(sc + ["hosts,FNA-FS02,backup logons"]))
        self.assertFalse(L.s4_m3().passed)

    def test_timeline_and_skew(self):
        self.w("m4/timeline.csv", TIMELINE)
        self.assertTrue(L.s4_m4().passed, L.s4_m4().render())
        self.w("m4/timeline.csv", TIMELINE.replace("2027-08-10 03:02:14,FNA-FS01,zeek", "2027-08-10 04:02:14,FNA-FS01,zeek"))
        self.assertFalse(L.s4_m4().passed)  # firewall local time left uncorrected

    def test_firewall_is_utc_plus_one(self):
        fw = L.soc("S4", "incident", "fw-lagos.csv").read_text().splitlines()
        first = next(l for l in fw if "203.0.113.140" in l)
        self.assertTrue(first.startswith("2027-08-10 04:02"))

    def test_proof(self):
        self.w("m4/timeline.csv", TIMELINE)
        _, total = d.s4_incident()
        body = " ".join(["word"] * 900)
        rep = "".join(f"## {h}\n{body if h == 'Timeline' else 'x'}\n" for h in
                      ["Executive summary", "Timeline", "Scope", "Root cause", "Impact", "Actions taken", "Recommendations", "Lessons learned"])
        rep += f"About {total / 1e9:.1f} GB left. T1621 T1133 T1021.001 T1003.001 T1567.002 T1490\n"
        self.w("proof/incident-report.md", rep)
        self.assertTrue(L.s4_proof().passed, L.s4_proof().render())


if __name__ == "__main__":
    unittest.main()
