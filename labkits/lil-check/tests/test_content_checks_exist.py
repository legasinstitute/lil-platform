"""Every 'lil-check NAME' a mission tells learners to run must exist in the kit."""
import re
import unittest
from pathlib import Path

from lilcheck import ai_everyone, data_analysis, grc, cc_checks, it_support, it_support2, office, checks, online_safety, soc_lab

COMMANDS = {"ai-bigram", "its-sysinfo", "seed", "setup", "doctor", "reset", "busy", "api", "vulnapp", "sigma-test", "soc-view", "soc-tree", "setup-check"}
CONTENT = Path(__file__).resolve().parents[3] / "content"


class ContentChecksExist(unittest.TestCase):
    @unittest.skipUnless(CONTENT.is_dir(), "content folder not present")
    def test_all_mentioned_checks_exist(self):
        names = set()
        for m in (checks, online_safety, cc_checks, soc_lab, ai_everyone, office, it_support, it_support2, grc, data_analysis):
            names |= set(m.CHECKS)
        missing = set()
        for p in CONTENT.rglob("en.md"):
            for n in re.findall(r"`lil-check ([a-z0-9-]+)`", p.read_text(encoding="utf-8")):
                if n not in COMMANDS and n not in names:
                    missing.add(f"{n} ({p.parent.name})")
        self.assertEqual(sorted(missing), [])


if __name__ == "__main__":
    unittest.main()
