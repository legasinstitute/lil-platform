import os
import shutil
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from lilcheck import it_support as I

KB = """# KB-00{n} Printer jams on every page

## Symptoms
Paper jams on every page.

## Cause
Worn rollers.

## Resolution
1. Open the tray.
2. Remove the paper.
3. Clean the rollers.

## Applies to
Finance printer.

Last reviewed: 2027-03-01
"""
REPLY = ("Hello Abena, thank you for reporting ticket {t}. Your account was locked after five wrong passwords, so I have reset it. "
         "Please sign in with the temporary password I sent by text and choose a new one. Our next update will be at 10:30 today. "
         "If anything else goes wrong, reply to this message. Kind regards, Ama")


class ITS(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        I.seed_m1()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, name, text):
        p = I.mod(1) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def ok(self, fn):
        r = fn()
        self.assertTrue(r.passed, r.render())

    def test_m1(self):
        self.w("tickets-triaged.csv", "id,type,impact,urgency,priority\n" + "".join(
            f"{i},{t},{im},{ur},{I.MATRIX[(im, ur)]}\n" for i, _, t, im, ur in I.TICKETS))
        self.ok(I.its_m1_m1)
        self.w("sla-results.csv", "id,response_due,resolve_due,breached\n" + "".join(f"{k},{a},{b},{c}\n" for k, (a, b, c) in I.clock_answers().items()))
        self.ok(I.its_m1_m2)
        self.w("replies-fixed.md", "".join(f"## R{n}\n{REPLY.format(t=t)}\n\n" for n, t in ((1, "T08"), (2, "T09"), (3, "T13"))))
        self.ok(I.its_m1_m3)
        for n in (1, 2, 3):
            self.w(f"kb/KB-00{n}-printer.md", KB.format(n=n))
        self.w("desk-handbook.md", "Priority, SLA, escalation, opening hours and category rules. " * 40)
        self.ok(I.its_m1_m4)

    def test_business_hours(self):
        self.assertEqual(I.add_business(datetime(2027, 3, 5, 16, 0), I.SLA["P2"][1]), datetime(2027, 3, 8, 15, 0))

    def test_empty_fails(self):
        for name, fn in I.CHECKS.items():
            self.assertFalse(fn().passed, name)
