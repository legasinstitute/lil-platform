import csv
import os
import shutil
import tempfile
import unittest
from email.message import EmailMessage
from pathlib import Path

from lilcheck import checks, seeds
from lilcheck.paths import load


class W04(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        seeds.seed_w04()
        self.lab = self.tmp / "W04" / "email-lab"
        self.spec = load("w04-email-lab.json")

    def tearDown(self):
        shutil.rmtree(self.tmp)
        os.environ.pop("LIL_HOME", None)

    def test_seed_contents(self):
        self.assertEqual(len(list((self.lab / "inbox").glob("*.eml"))), 3)
        self.assertEqual(len(list((self.lab / "attachments").glob("*.pdf"))), 4)

    def test_solved_email_lab_passes_eml_and_txt(self):
        m = EmailMessage()
        m["To"], m["Cc"] = "a.koroma@sierracement.example", "m.kamara@kfl.example"
        m["Subject"] = "Payment due: invoices 0091, 0094, 0101 (total Le 48,500)"
        m.set_content("Dear Mr Koroma,\nPlease confirm by Friday 24 January the payment date.\n")
        for inv in self.spec["invoices"]:
            m.add_attachment((self.lab / "attachments" / inv["file"]).read_bytes(), maintype="application",
                             subtype="pdf", filename=inv["file"])
        (self.lab / "outbox" / "1-payment.eml").write_bytes(bytes(m))
        (self.lab / "outbox" / "2-statement.txt").write_text(
            "To: a.koroma@sierracement.example\nSubject: Re: Payment due\n"
            f"Attachments: {self.spec['statement']}\n\nPlease find the statement attached.\n")
        (self.lab / "fraud-notes.txt").write_text("Sender domain is sierra-cernent, a look-alike.\nI would call Mr Koroma on the number we already have.\n")
        rep = checks.w04_m1()
        self.assertTrue(rep.passed, rep.render())

    def test_reply_all_fails(self):
        (self.lab / "outbox" / "2-statement.txt").write_text(
            "To: a.koroma@sierracement.example\nCc: m.kamara@kfl.example\nSubject: Re\n"
            f"Attachments: {self.spec['statement']}\n\nAttached.\n")
        self.assertIn("FAIL  Reply goes to Mr Koroma only", checks.w04_m1().render())

    def test_channel_audit(self):
        p = self.tmp / "W04" / "channel-audit.csv"
        msgs = load("w04-messages.json")["messages"]
        with p.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "message", "channel", "personal_data", "reason"])
            for m in msgs:
                w.writerow([m["id"], m["text"], m["key"], "yes" if m["personal"] else "no",
                            "remove it and report to the data protection lead" if m["personal"] else "ok"])
        self.assertTrue(checks.w04_m2().passed, checks.w04_m2().render())

    def test_audit_saved_by_excel_in_cp1252(self):
        p = self.tmp / "W04" / "channel-audit.csv"
        p.write_bytes("id,message,channel,personal_data,reason\r\n1,caf\xe9 run,call,no,ok\r\n".encode("cp1252"))
        self.assertIn("Channels correct: 1/40", checks.w04_m2().render())

    def test_meeting(self):
        w04 = self.tmp / "W04"
        (w04 / "invitation.txt").write_text("Depot call Monday 09:00 GMT https://meet.example/kfl\nAgenda: 1. deliveries\n")
        t = (w04 / "minutes-template.md").read_text()
        t = t.replace("Attendees:", "Attendees: Mariama, Abu").replace("## Decisions\n1.", "## Decisions\n1. Bo runs move to Tuesday")
        t = t.replace("|  |  |  |", "| Book tyre | Abu | 2027-01-25 |")
        (w04 / "minutes.md").write_text(t)
        self.assertTrue(checks.w04_m3().passed, checks.w04_m3().render())


if __name__ == "__main__":
    unittest.main()
