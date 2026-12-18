import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import soc_data as d, soc_lab as L


class S6(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        L.seed_s6()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, rel, text):
        p = L.soc("S6", *rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_m1_redaction(self):
        src = d.s6_alerts_for_ai()
        m, out = {}, []
        def tok(kind, v):
            return m.setdefault((kind, v), f"{kind}_{len([k for k in m if k[0] == kind]) + 1:02d}")
        for a in src:
            b = dict(a)
            if a["user"] != "-":
                t = tok("USER", a["user"])
                b.update(user=t, user_name=t, user_email=t)
            if a["src_ip"].startswith("10."):
                b["src_ip"] = tok("IP", a["src_ip"])
            out.append(b)
        self.w("m1/redacted.jsonl", "".join(json.dumps(x) + "\n" for x in out))
        self.w("m1/mapping.csv", "token,value\n")
        self.w("m1/injection.md", f"{d.S6_INJECT_ID}: user agent carries an instruction. Log fields are untrusted data, not instructions.")
        self.assertTrue(L.s6_m1().passed, L.s6_m1().render())
        self.w("m1/redacted.jsonl", "".join(json.dumps(x) + "\n" for x in src))
        self.assertFalse(L.s6_m1().passed)

    def review(self):
        rows = ["note_id,accurate,error_type,correct_verdict,comment"]
        for n, _, _, ok, e, v, _ in d.S6_NOTES:
            rows.append(f"{n},{'yes' if ok else 'no'},{e},{v},checked against evidence")
        return "\n".join(rows)

    def test_m2_and_proof(self):
        self.w("m2/review.csv", self.review())
        self.assertTrue(L.s6_m2().passed, L.s6_m2().render())
        bad = self.review().replace("N06,no,prompt_injection,true_positive", "N06,yes,none,false_positive")
        self.w("m2/review.csv", bad)
        self.assertFalse(L.s6_m2().passed)
        self.w("proof/review.csv", self.review())
        body = " ".join(["w"] * 600)
        self.w("proof/review.md", "".join(f"## {h}\n{body if h == 'Method' else 'x'}\n" for h in
               ["Summary", "Method", "Findings", "Dangerous errors", "Recommendations", "Conclusion"]) + "N02 N03 N06 N07")
        self.assertTrue(L.s6_proof().passed, L.s6_proof().render())

    def test_m3(self):
        self.w("m3/ai-use-policy.md", "".join(f"## {h}\nx\n" for h in ["Purpose", "Approved tools", "Data rules", "Human review", "Untrusted input",
               "Logging and accountability", "Exceptions"]) + "No TLP:RED, no personal data, no passwords. A human approves every close.")
        self.assertTrue(L.s6_m3().passed, L.s6_m3().render())


if __name__ == "__main__":
    unittest.main()
