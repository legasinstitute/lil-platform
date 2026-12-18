import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from lilcheck import soc_data, soc_lab

TUNED = soc_data.NOISY_RULE.replace("  condition: selection_image and selection_flags", r"""  filter_deploy:
    ParentImage: 'C:\Program Files\KFL\deploy\agent.exe'
    Signer: 'KFL Code Signing'
  filter_monitoring:
    CommandLine|contains: '-File "C:\ProgramData\KFLMon\check.ps1"'
    ParentImage|endswith: '\svchost.exe'
  filter_jump:
    Computer: 'NBO-SOC-JUMP01'
  condition: selection_image and selection_flags and not 1 of filter_*""")

RULES = {
    "office": ("process_creation", "attack.t1204.002", "ParentImage|endswith: ['\\EXCEL.EXE', '\\WINWORD.EXE']\n    Image|endswith: ['\\cmd.exe', '\\powershell.exe']\n    CommandLine|contains: ' -enc'", "office-macro-chain"),
    "spray": ("security", "attack.t1110.003", "EventID: 4625\n    IpAddress: '198.51.100.23'", "password-spray"),
    "cleared": ("security", "attack.t1070.001", "EventID: 1102", "log-cleared"),
    "sshpw": ("linux_auth", "attack.t1110", "program: sshd\n    auth_method: password\n    message|startswith: 'Accepted password'", "ssh-bruteforce-success"),
    "stoplog": ("cloudtrail", "attack.t1562.008", "eventName: [StopLogging, DeleteTrail]", "cloudtrail-stoplogging"),
}


def rule_text(i, cat, tag, sel):
    return (f"title: Rule {i}\nid: 00000000-0000-4000-8000-00000000000{i}\nlevel: high\nlogsource: {{category: {cat}}}\n"
            f"tags: [{tag}]\nfalsepositives: [none known]\ndetection:\n  selection:\n    {sel}\n  filter:\n    change: CHG-1101\n  condition: selection and not filter\n")


class S3(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        soc_lab.seed_s3()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def test_noisy_rule_is_noisy_and_tuning_passes(self):
        self.assertFalse(soc_lab.s3_m4().passed)
        soc_lab.soc("S3", "noisy", "suspicious_powershell.yml").write_text(TUNED)
        (soc_lab.soc("S3", "m4")).mkdir(parents=True)
        soc_lab.soc("S3", "m4", "tuning-note.md").write_text("notes")
        self.assertTrue(soc_lab.s3_m4().passed, soc_lab.s3_m4().render())

    def write_rules(self, base):
        benign = [json.loads(l) for l in soc_lab.soc("S3", "benign-2w.jsonl").read_text().splitlines()[:200]]
        for i, (name, (cat, tag, sel, aset)) in enumerate(RULES.items(), 1):
            (base / "rules").mkdir(parents=True, exist_ok=True)
            (base / "rules" / f"{name}.yml").write_text(rule_text(i, cat, tag, sel))
            t = base / "tests" / name
            t.mkdir(parents=True, exist_ok=True)
            (t / "positive.jsonl").write_text(soc_data.jl(soc_data.s3_attack_sets()[aset]))
            (t / "negative.jsonl").write_text(soc_data.jl(benign))
            (base / "docs").mkdir(exist_ok=True)
            (base / "docs" / f"{name}.md").write_text("# runbook")

    def test_rules_and_tests(self):
        self.write_rules(soc_lab.soc("S3"))
        self.assertTrue(soc_lab.s3_m2().passed, soc_lab.s3_m2().render())
        (soc_lab.soc("S3", "m3")).mkdir()
        soc_lab.soc("S3", "m3", "results.md").write_text("results")
        self.assertTrue(soc_lab.s3_m3().passed, soc_lab.s3_m3().render())

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_proof_repo(self):
        repo = soc_lab.soc("S3", "kfl-detections")
        shutil.copytree(soc_lab.soc("S3", "template-repo"), repo)
        self.write_rules(repo)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org"}
        subprocess.run(["git", "init", "-q", str(repo)], check=True, env=env)
        for k in range(6):
            (repo / f"step{k}.txt").write_text(str(k))
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", f"step {k}"], check=True, env=env)
        self.assertTrue(soc_lab.s3_proof().passed, soc_lab.s3_proof().render())
        out = subprocess.run(["python3" if shutil.which("python3") else "python", str(repo / "tools" / "lil-check.pyz"), "sigma-test", "--all", str(repo)],
                             capture_output=True, text=True)
        self.assertIn("5/5 rule(s) passed", out.stdout)


if __name__ == "__main__":
    unittest.main()
