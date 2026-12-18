import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import grc as G


def doc(heads, words=520, extra=""):
    per = words // len(heads) // 6 + 2
    return extra + "".join(f"## {h}\n" + "This section is clear and specific. " * per + "\n" for h in heads)


def policy(name):
    return f"# {name} policy\nVersion: 1.0\nOwner: Head of Risk\n" + doc(["Purpose", "Scope", "Policy statements", "Roles", "Exceptions", "Review"], 320)


def register(n):
    rows = ["id,risk,owner,likelihood,impact,inherent_score,treatment,controls,residual_likelihood,residual_impact,residual_score"]
    for i in range(n):
        rows.append(f"R{i},Risk {i},Head of IT,4,4,16,mitigate,MFA and tested offline backups,2,3,6")
    return "\n".join(rows) + "\n"


class GRC(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in G.SEEDS.values():
            s()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, base, name, text):
        p = base / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def ok(self, fn):
        r = fn()
        self.assertTrue(r.passed, r.render())

    def cls(self, base, name, col, items):
        self.w(base, name, f"id,{col}\n" + "".join(f"{i},{v}\n" for i, v in items))

    def test_g1_g3(self):
        self.cls(G.g(1), "lines.csv", "line", [(i, v) for i, _, v in G.LINES]); self.ok(G.grc_g1_m1)
        self.cls(G.g(1), "vocabulary.csv", "term", [(i, v) for i, _, v in G.VOCAB]); self.ok(G.grc_g1_m2)
        self.w(G.g(1), "governance-charter.md", doc(["Purpose", "Roles", "Three lines", "Risk appetite", "Reporting", "Review"], extra="The board risk committee sets the appetite.\n")); self.ok(G.grc_g1_m3)
        self.cls(G.g(2), "functions.csv", "function", [(i, v) for i, _, v in G.CSF]); self.ok(G.grc_g2_m1)
        self.w(G.g(2), "gaps.csv", "category,gap,priority_score\n" + "".join(f"{c},{t - cu},{(t - cu) * i}\n" for c, cu, t, i in G.PROFILE))
        self.w(G.g(2), "top3.txt", ",".join(G.csf_priorities())); self.ok(G.grc_g2_m2)
        self.w(G.g(2), "csf-profile.md", doc(["Summary", "Scope", "Current profile", "Target profile", "Gaps and priorities", "Roadmap"], extra=" ".join(G.csf_priorities()) + "\n")); self.ok(G.grc_g2_m3)
        self.cls(G.g(3), "clauses.csv", "clause", [(i, v) for i, _, v in G.CLAUSES]); self.ok(G.grc_g3_m1)
        self.cls(G.g(3), "themes.csv", "theme", [(i, v) for i, _, v in G.THEMES]); self.ok(G.grc_g3_m2)
        self.w(G.g(3), "soa.csv", "control,applicable,justification,status\n" + "".join(f"A{i},{'no' if i == 1 else 'yes'},Because KFL processes customer data here,{'not_applicable' if i == 1 else 'implemented'}\n" for i in range(1, 13)))
        self.w(G.g(3), "isms-scope.md", doc(["Scope", "Interested parties", "Boundaries", "Exclusions"], 260)); self.ok(G.grc_g3_m3)

    def test_g4_g6(self):
        self.w(G.g(4), "scored.csv", "id,score,rating\n" + "".join(f"{i},{l * m},{G.rating(l * m)}\n" for i, _, l, m in G.RISKS))
        self.w(G.g(4), "heat-map.md", ("| a | b | c | d | e | f |\n") * 7); self.ok(G.grc_g4_m1)
        self.cls(G.g(4), "treatments.csv", "treatment", [(i, v) for i, _, v in G.TREAT]); self.ok(G.grc_g4_m2)
        self.w(G.g(4), "risk-register.csv", register(10)); self.ok(G.grc_g4_m3)
        self.cls(G.g(5), "document-types.csv", "type", [(i, v) for i, _, v in G.DOCS]); self.ok(G.grc_g5_m1)
        self.w(G.g(5), "control-types.csv", "id,function,category\n" + "".join(f"{i},{f},{c}\n" for i, _, f, c in G.CONTROLS)); self.ok(G.grc_g5_m2)
        for f, n in G.POLICIES.items():
            self.w(G.g(5), f, policy(n))
        self.ok(G.grc_g5_m3)
        self.cls(G.g(6), "evidence-review.csv", "sufficient", [(i, v) for i, *_, v in G.EVID]); self.ok(G.grc_g6_m1)
        self.cls(G.g(6), "test-results.csv", "result", G.exceptions().items()); self.ok(G.grc_g6_m2)
        f = "Condition: x\nCriteria: y\nCause: z\nEffect: e\nRecommendation: r\nRating: high\n"
        self.w(G.g(6), "audit-findings.md", f"## Finding 1\n{f}AR009 AR041\n## Finding 2\n{f}AR023 AR052\n"); self.ok(G.grc_g6_m3)

    def test_g7_g9(self):
        self.cls(G.g(7), "lawful-bases.csv", "basis", [(i, v) for i, _, v in G.BASES])
        self.cls(G.g(7), "principles.csv", "principle", [(i, v) for i, _, v in G.PRINCIPLES]); self.ok(G.grc_g7_m1)
        self.cls(G.g(7), "breach-decisions.csv", "notify_regulator", [(i, v) for i, _, v in G.BREACH])
        self.w(G.g(7), "breach-notice.md", "What happened: email. Data: salaries. Steps taken: recall. Contact: DPO. Sent within 72 hours.\n"); self.ok(G.grc_g7_m2)
        self.w(G.g(7), "ropa.csv", ",".join(G.ROPA_COLS) + "\n" + "".join(f"Act{i},Pay staff,contract,bank details,staff,bank,7 years,encrypted\n" for i in range(6)))
        self.w(G.g(7), "dpia.md", doc(["Description", "Necessity", "Risks to people", "Measures", "Residual risk", "Decision"], 420)); self.ok(G.grc_g7_m3)
        self.cls(G.g(8), "tiers.csv", "tier", [(i, v) for i, _, v in G.VENDORS]); self.ok(G.grc_g8_m1)
        self.cls(G.g(8), "questionnaire-review.csv", "finding", [(i, v) for i, _, v in G.REVIEW]); self.ok(G.grc_g8_m2)
        self.w(G.g(8), "vendor-assessment.md", doc(["Supplier", "Tier", "Findings", "Contract requirements", "Decision", "Monitoring"], extra="Decision: conditional approval.\n")); self.ok(G.grc_g8_m3)
        self.cls(G.g(9), "ai-tiers.csv", "tier", [(i, v) for i, _, v in G.AIUSE]); self.ok(G.grc_g9_m1)
        self.cls(G.g(9), "rmf.csv", "function", [(i, v) for i, _, v in G.RMF]); self.ok(G.grc_g9_m2)
        self.w(G.g(9), "ai-policy.md", doc(["Purpose", "Scope", "Allowed uses", "Prohibited uses", "Data rules", "Human oversight", "Inventory and review"],
                                            extra="No personal data in AI tools; a human checks outputs.\n")); self.ok(G.grc_g9_m3)

    def test_capstone(self):
        self.w(G.cap(), "risk-register.csv", register(15))
        for n in ("a", "b", "c"):
            self.w(G.cap(), f"policies/{n}.md", policy(n))
        self.w(G.cap(), "audit-report.md", doc(["Objective", "Scope", "Method", "Sample", "Findings", "Conclusion"], 700)); self.ok(G.grc_cap_m1)
        self.w(G.cap(), "board-briefing.md", doc(["Summary", "Top risks", "Compliance", "Decisions needed"], 500, "Risk appetite and budget of $40,000.\n")); self.ok(G.grc_cap_m2)

    def test_empty_fails(self):
        shutil.rmtree(self.tmp / "GRC")
        for name, fn in G.CHECKS.items():
            self.assertFalse(fn().passed, name)
