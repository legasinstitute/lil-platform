import json
import os
import shutil
import tempfile
import unittest
import uuid
from pathlib import Path

from lilcheck import soc_data as d, soc_lab as L

RULE = r"""title: Scheduled task runs rundll32 on an AppData DLL
id: 2f8a4c1e-1b7d-4e55-9a10-3c6b2d7e8f90
status: experimental
level: high
tags: [attack.persistence, attack.t1053.005, attack.t1218.011]
logsource: {category: process_creation, product: windows}
falsepositives: [unknown]
detection:
  selection:
    Image|endswith: '\schtasks.exe'
    CommandLine|contains|all: ['/create', 'rundll32', '\AppData\Roaming\']
  condition: selection
"""


def sid(t):
    return f"{t}--{uuid.uuid4()}"


class S5(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        L.seed_s5()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, rel, text):
        p = L.soc("S5", *rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_m1(self):
        rows = ["type,value,confidence,source"] + [f"{k},{v},{'low' if v == d.S5_LOW_CONF else 'high'},report" for k, vs in d.S5_IOCS.items() for v in vs]
        self.w("m1/intel.csv", "\n".join(rows))
        self.w("m1/ttps.csv", "technique,name,evidence\n" + "\n".join(f"{t},x,report" for t in d.S5_TTPS))
        self.w("m1/summary.md", "TLP:AMBER\nBehaviour is harder to change than indicators (Pyramid of Pain).")
        self.assertTrue(L.s5_m1().passed, L.s5_m1().render())

    def test_m2_stix(self):
        ts = "2027-09-28T10:00:00.000Z"
        base = {"spec_version": "2.1", "created": ts, "modified": ts}
        mark = {"type": "marking-definition", "id": sid("marking-definition"), **base, "name": "TLP:AMBER"}
        ta = {"type": "threat-actor", "id": sid("threat-actor"), "name": "GRAIN TIDE", **base, "object_marking_refs": [mark["id"]]}
        ap = {"type": "attack-pattern", "id": sid("attack-pattern"), "name": "Scheduled Task", **base,
              "external_references": [{"source_name": "mitre-attack", "external_id": "T1053.005"}]}
        inds = [{"type": "indicator", "id": sid("indicator"), **base, "pattern_type": "stix", "valid_from": ts, "pattern": p}
                for p in ("[domain-name:value = 'cdn-update.test']", "[ipv4-addr:value = '198.51.100.77']", f"[file:hashes.'SHA-256' = '{d.S5_HASH}']")]
        rels = [{"type": "relationship", "id": sid("relationship"), **base, "relationship_type": "indicates", "source_ref": i["id"], "target_ref": ta["id"]} for i in inds]
        rels.append({"type": "relationship", "id": sid("relationship"), **base, "relationship_type": "uses", "source_ref": ta["id"], "target_ref": ap["id"]})
        self.w("m2/bundle.json", json.dumps({"type": "bundle", "id": sid("bundle"), "objects": [mark, ta, ap] + inds + rels}))
        self.assertTrue(L.s5_m2().passed, L.s5_m2().render())

    def test_m3_m4_proof(self):
        self.w("m3/sweep.csv", "ioc,host,first_seen_utc,last_seen_utc,count,assessment\n"
               "parcel-status.example,LOS-OPS-07,2027-09-12 09:14:03,2027-09-30,5000,compromised\n"
               "cdn-update.test,ACC-FIN-03,2027-09-19 14:02:51,2027-09-19,1,blocked download\n"
               "192.0.2.150,LOS-FIN-01,2027-09-01,2027-09-30,9,shared hosting benign\n")
        self.w("m3/notes.md", "kfl-portal-login.example: no hits")
        self.assertTrue(L.s5_m3().passed, L.s5_m3().render())
        self.w("m4/hunt-findings.csv", "host,evidence,technique\nLOS-OPS-07,task,T1053.005\nNBO-OPS-02,task,T1053.005\n")
        self.w("m4/new-indicators.csv", "type,value,evidence\ndomain,status-relay.test,beacon\n")
        self.w("m4/hunt-notes.md", "Hypothesis: GRAIN TIDE persistence exists. Median interval 301 s.")
        self.assertTrue(L.s5_m4().passed, L.s5_m4().render())
        self.w("proof/rules/task.yml", RULE)
        body = " ".join(["w"] * 700)
        self.w("proof/hunt-report.md", "".join(f"## {h}\n{body if h == 'Method' else 'x'}\n" for h in
               ["Hypothesis", "Data sources", "Method", "Findings", "Detections", "Intelligence gaps", "Recommendations"]) + "LOS-OPS-07 NBO-OPS-02 status-relay.test")
        self.assertTrue(L.s5_proof().passed, L.s5_proof().render())


if __name__ == "__main__":
    unittest.main()
