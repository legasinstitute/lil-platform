import os
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from lilcheck import it_support2 as J
from lilcheck.it_support import MATRIX


def proof(heads, words=420):
    return "".join(f"## {h}\n" + "Clear steps for a new colleague. " * (words // (5 * len(heads)) + 1) + "\n" for h in heads)


KBA = "## Symptoms\nx\n## Cause\nx\n## Resolution\n1. a\n2. b\n3. c\n## Applies to\nx\nLast reviewed: 2027-04-12\n"


class ITSAll(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in J.SEEDS.values():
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

    def qa(self, d):
        return "question,answer\n" + "".join(f"{k},{v}\n" for k, v in d.items())

    def test_u3(self):
        b = J.mod(3)
        self.w(b, "acl-findings.csv", "id,issue\n" + "".join(f"{f},{i}\n" for f, i in J.ACL_ISSUES.items()))
        self.w(b, "acl-fixes.ps1", 'icacls D:\\Shares\\Finance /remove Everyone\nicacls D:\\Shares\\HR /grant "KFL\\HR-RW:(OI)(CI)M"\n')
        self.ok(J.its_m3_m1)
        self.w(b, "pc-actions.csv", "pc,update_overdue,unapproved\n" + "".join(f"{p},{o},{u}\n" for p, (o, u) in J.pc_answers().items()))
        self.ok(J.its_m3_m2)
        self.w(b, "event-answers.csv", self.qa(J.event_answers()))
        self.w(b, "windows-runbook.md", proof(["New PC build", "Users and groups", "Updates", "Software", "Event logs", "Remote support"]))
        self.ok(J.its_m3_m3)

    def test_u4(self):
        b = J.mod(4)
        self.w(b, "files-answers.csv", self.qa(J.tree_answers()))
        self.w(b, "commands.md", "find share -name '*.pdf' | wc -l\ndu -sb share/archive\nls -lS\nfind share ! -newermt 2026-01-01\n")
        self.ok(J.its_m4_m1)
        self.w(b, "system-answers.csv", self.qa(J.SYS_ANS))
        self.ok(J.its_m4_m2)
        self.w(b, "log-answers.csv", self.qa(J.log_answers()))
        self.w(b, "linux-runbook.md", proof(["New user", "Software and updates", "Services", "Disk space", "Logs", "Remote help"]))
        self.ok(J.its_m4_m3)

    def test_tree_sizes(self):
        files = [p for p in (J.mod(4) / "share").rglob("*") if p.is_file()]
        self.assertEqual(sum(f.stat().st_size for f in files if "archive" in f.parts), int(J.tree_answers()["q3"]))

    def test_u5(self):
        b = J.mod(5)
        self.w(b, "ipconfig-findings.csv", "id,issue\n" + "".join(f"{h},{x}\n" for h, *_, x in J.IPCONF))
        self.ok(J.its_m5_m1)
        self.w(b, "network-diagnosis.csv", "id,fault\n" + "".join(f"{i},{f}\n" for i, _, f in J.NET_CASES))
        self.ok(J.its_m5_m2)
        self.w(b, "subnets.csv", "cidr,network,broadcast,usable_hosts\n" + "".join(f"{c},{a},{b2},{n}\n" for c, (a, b2, n) in J.subnet_answers().items()))
        self.w(b, "network-report.md", proof(["Summary", "Symptoms", "Tests", "Cause", "Fix", "Prevention"]))
        self.ok(J.its_m5_m3)

    def test_u6(self):
        b = J.mod(6)
        self.w(b, "password-decisions.csv", "id,decision\n" + "".join(f"{i},{d}\n" for i, _, d in J.PW))
        self.w(b, "mfa-ranking.txt", "\n".join(J.MFA))
        self.ok(J.its_m6_m1)
        self.w(b, "jml-actions.csv", "id,action,groups_add,groups_remove\n" + "".join(f"{i},{a},{ad},{rm}\n" for i, (a, ad, rm) in J.jml_answers().items()))
        self.ok(J.its_m6_m2)
        self.w(b, "access-review.csv", "id,finding\n" + "".join(f"{a.lower()},{f}\n" for a, f in J.REVIEW.items()))
        self.w(b, "jml-procedure.md", proof(["Joiners", "Movers", "Leavers", "Approvals", "MFA", "Access review"]))
        self.ok(J.its_m6_m3)

    def test_u7(self):
        b = J.mod(7)
        self.w(b, "printer-diagnosis.csv", "id,cause\n" + "".join(f"{i},{c}\n" for i, _, c in J.PRINTER))
        self.ok(J.its_m7_m1)
        self.w(b, "mobile-findings.csv", "id,finding\n" + "".join(f"{d[0]},{d[7]}\n" for d in J.DEVICES))
        self.ok(J.its_m7_m2)
        self.w(b, "peripheral-diagnosis.csv", "id,cause\n" + "".join(f"{i},{c}\n" for i, _, c in J.PERIPH))
        self.w(b, "device-guide.md", proof(["Printers", "Mobile devices", "Audio and video", "Docks and monitors", "When to escalate"]))
        self.ok(J.its_m7_m3)

    def test_u8(self):
        b = J.mod(8)
        self.w(b, "hygiene.csv", "pc,issues\n" + "".join(f"{p},{';'.join(v)}\n" for p, v in J.hygiene_answers().items()))
        self.ok(J.its_m8_m1)
        self.w(b, "backup-answers.csv", "question,answer\nq1,hr-share\nq2,destination full\nq3,tracker-db\n")
        with zipfile.ZipFile(b / "backups" / "finance-2027-04-10.zip") as z:
            data = z.read("finance/invoices-march.csv")
        (b / "restored").mkdir()
        (b / "restored" / "invoices-march.csv").write_bytes(data)
        import hashlib
        self.w(b, "restore-record.md", f"## What was restored\nx\n## Steps\nx\n## Result\nSHA-256 {hashlib.sha256(data).hexdigest()}\n## Time taken\n5 min\n## Issues found\nnone\n")
        self.ok(J.its_m8_m2)

    def test_capstone(self):
        b = J.cap()
        self.w(b, "ticket-log.csv", "id,type,impact,urgency,priority,category,escalated_to,action\n" + "".join(
            f"{q[0]},{q[2]},{q[3]},{q[4]},{MATRIX[(q[3], q[4])]},{q[5]},{q[6] or 'none'},resolved and documented in the ticket\n" for q in J.QUEUE))
        self.ok(J.its_cap_m1)
        self.w(b, "week-report.md", proof(["Summary", "Volume", "Priorities and SLA", "Escalations", "Problems", "Improvements"], 600))
        for n in (1, 2):
            self.w(b, f"kb/KB-10{n}-x.md", KBA)
        self.w(b, "handover.md", "Open: C11 backup, C16 Wi-Fi, C20 firewall change. " * 12)
        self.ok(J.its_cap_m2)

    def test_empty_fails(self):
        shutil.rmtree(self.tmp / "ITS")
        for name, fn in J.CHECKS.items():
            self.assertFalse(fn().passed, name)
