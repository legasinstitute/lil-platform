import csv
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import online_safety as osc
from lilcheck.paths import load


def fill_csv(path, values):
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    for row in rows:
        row.update(values(row))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def answer_yaml(path, value="yes"):
    path.write_text(path.read_text(encoding="utf-8").replace('""', value), encoding="utf-8")


class OS(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in osc.SEEDS.values():
            s()

    def tearDown(self):
        shutil.rmtree(self.tmp)
        os.environ.pop("LIL_HOME", None)

    def ok(self, name):
        rep = osc.CHECKS[name]()
        self.assertTrue(rep.passed, rep.render())

    def test_w01(self):
        key = load("os-w01-audit-key.json")["key"]
        fill_csv(osc.week(1) / "password-audit.csv", lambda r: {"likely_attack": key[int(r["id"])] if isinstance(next(iter(key)), int) else key[r["id"]], "why": "short and predictable pattern"})
        self.ok("os-w01-m1")
        accounts = list(csv.DictReader((osc.week(1) / "kfl-accounts.csv").open(encoding="utf-8")))
        with (osc.week(1) / "vault-entries.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Title", "URL", "Group"])
            for a in accounts:
                w.writerow([a["title"], a["url"], a["group"]])
        self.ok("os-w01-m2")
        answer_yaml(osc.week(1) / "mfa-record.yaml", "authenticator app")
        g = osc.week(1) / "mfa-guide-template.md"
        g.write_text(g.read_text() + ("Use an authenticator app or a passkey. Keep recovery codes offline in an envelope. " * 12))
        self.ok("os-w01-m3")

    def test_w01_password_column_fails(self):
        (osc.week(1) / "vault-entries.csv").write_text("Title,Password\nKFL website admin,x\n")
        self.assertFalse(osc.CHECKS["os-w01-m2"]().passed)

    def test_w02(self):
        emails = {e["id"]: e for e in load("os-w02-emails.json")["emails"]}
        fill_csv(osc.week(2) / "email-sort.csv", lambda r: {"verdict": emails[r["id"]]["verdict"],
                 "signs": " ".join(map(str, emails[r["id"]]["signs"])), "link_domain": emails[r["id"]]["link_domain"]})
        self.ok("os-w02-m1")
        msgs = {m["id"]: m for m in load("os-w02-messages.json")["messages"]}
        fill_csv(osc.week(2) / "messages-sort.csv", lambda r: {"verdict": msgs[r["id"]]["verdict"], "pattern": msgs[r["id"]]["pattern"]})
        self.ok("os-w02-m2")
        mm = osc._key("os-w02-mobile-money-cases.csv", "fraud_type_key")
        words = {"wrong-transfer": "wrong transfer", "fake-customer-care": "fake customer care", "sim-swap": "SIM swap",
                 "fake-agent": "fake agent", "fake-promotion-ussd": "fake prize USSD code", "impersonation": "impersonation of a relative",
                 "fake-payment-proof": "fake payment screenshot", "otp-theft": "OTP theft"}
        fill_csv(osc.week(2) / "mobile-money-cases.csv", lambda r: {"fraud_type": words[mm[r["id"]]], "stopping_point": "first call", "correct_action": "hang up and check the app"})
        self.ok("os-w02-m3")
        ck = osc._key("os-w02-clicked-scenarios.csv", "first_action_key")
        acts = {"change-password-from-safe-device": "change the password from a safe device", "disconnect-and-report": "disconnect from the network",
                "call-provider-official-number": "call the provider on the official number", "close-and-report": "close the page and report"}
        fill_csv(osc.week(2) / "clicked-scenarios.csv", lambda r: {"action_1": acts[ck[r["id"]]], "action_2": "report", "action_3": "check"})
        card = osc.week(2) / "clicked-card-template.md"
        card.write_text(card.read_text().replace("Report to:", "Report to: Ibrahim, KFL IT") + ("Act fast, change passwords, call the provider. " * 20))
        self.ok("os-w02-m4")

    def test_w03(self):
        for f in ("phone-checklist.yaml", "browser-record.yaml", "social-checkup.yaml"):
            answer_yaml(osc.week(3) / f)
        (osc.week(3) / "wifi-rules.md").write_text("Ask staff for the network name. Use mobile data for money. " * 6)
        key = osc._key("os-w03-practice-posts.csv", "key")
        fill_csv(osc.week(3) / "practice-posts.csv", lambda r: {"verdict": key[r["id"]], "why": "reason"})
        for m in ("os-w03-m1", "os-w03-m2", "os-w03-m3", "os-w03-m4"):
            self.ok(m)

    def test_w04(self):
        answer_yaml(osc.week(4) / "backup-record.yaml", "2027-03-01")
        self.ok("os-w04-m1")
        s = osc.week(4) / "recovery-sheet.md"
        s.write_text(s.read_text().replace("| IMEI (dial *#06#) |  |", "| IMEI (dial *#06#) | 356938035643809 |")
                     .replace("|  |  |  |\n| Mobile money", "| website |  |\n| Mobile money")
                     + "\nSources: operator website, provider website, SIM pack. " + "Kept at home in an envelope. " * 10)
        self.ok("os-w04-m2")
        c = osc.week(4) / "consent-note.md"
        c.write_text(c.read_text().replace("date):", "date): verbal consent given, 2027-03-02"))
        answer_yaml(osc.week(4) / "safety-assessment.yaml", "no")
        p = osc.week(4) / "safety-plan.md"
        p.write_text(p.read_text().replace("## Next steps", "## Next steps\n| Install a password manager | Owner | 2027-03-09 |")
                     .replace("## Three rules to remember\n1.\n2.\n3.", "## Three rules to remember\n1. Never share a code\n2. Check money in the app\n3. Lock your phone")
                     + "Shop B sells provisions and uses mobile money daily. " * 20)
        self.ok("os-w04-project")
        p.write_text(p.read_text() + "\nOwner phone: +232 76 123 456\n")
        self.assertFalse(osc.CHECKS["os-w04-project"]().passed)


if __name__ == "__main__":
    unittest.main()
