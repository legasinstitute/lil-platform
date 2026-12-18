import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lilcheck import ai_everyone as A


class AI(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in A.SEEDS.values():
            s()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def w(self, wk, name, text):
        p = A.week(wk) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_week1(self):
        self.w(1, "systems-classified.csv", "id,type,reason\n" + "".join(f"{i},{t},because it does so\n" for i, _, t in A.SYSTEMS))
        self.w(1, "tasks-fit.csv", "id,fit,reason\n" + "".join(f"{i},{f},reason\n" for i, _, f in A.TASKS))
        self.assertTrue(A.ai_w01_m1().passed, A.ai_w01_m1().render())
        notes = (f"{A.generate(7, 30)}\n{A.generate(7, 30, temperature=0.3)}\n{A.generate(7, 30, temperature=2.0)}\n"
                 "It predicts the next word from counts. It does not check whether a sentence is true.")
        self.w(1, "generator-notes.md", notes)
        self.assertTrue(A.ai_w01_m2().passed, A.ai_w01_m2().render())
        self.w(1, "answers-checked.csv", "id,accurate,error_type,evidence\n" + "".join(
            f"{i},{'yes' if ok else 'no'},{e},facts sheet line\n" for i, _, _, ok, e in A.ANSWERS_W1))
        self.assertTrue(A.ai_w01_m3().passed, A.ai_w01_m3().render())
        self.w(1, "generator-notes.md", "predict next word; not true")
        self.assertFalse(A.ai_w01_m2().passed)

    def test_week2(self):
        p = "".join(f"## Prompt {n}\nRole: KFL office assistant.\nTask: draft it.\nContext: {'detail ' * 30}\nFormat: bullets.\nConstraints: under 100 words.\n" for n in range(1, 7))
        self.w(2, "prompts.md", p)
        self.assertTrue(A.ai_w02_m1().passed, A.ai_w02_m1().render())
        self.w(2, "claim-check.csv", "claim,source,verdict,fix\n" + "".join(f"{n},kfl-facts.md,{v},{'fixed' if v == 'incorrect' else ''}\n" for n, _, v in A.CLAIMS))
        self.w(2, "notice-final.md", "Freetown city parcels arrive within 24 hours. Helpline 08:00 to 18:00, Monday to Saturday. Pay by mobile money or bank transfer.")
        self.assertTrue(A.ai_w02_m2().passed, A.ai_w02_m2().render())
        lib = "".join(f"## Prompt {n}\nPurpose: x\nPrompt: y\nRemove before pasting: names\nHow to check: facts sheet\n" for n in range(1, 9))
        self.w(2, "prompt-library.md", lib)
        self.assertTrue(A.ai_w02_m3().passed, A.ai_w02_m3().render())

    def test_week3(self):
        self.w(3, "email-final.md", "Subject: Your parcel KFL-88213 is late\n\nDear Mrs Kamara,\n\nYour parcel is delayed by the Bo road closure. "
               "It will arrive on Friday 14 March. Call 08:00 to 18:00 if you need us.\n\nKFL Customer Care\n\nDrafted with AI and checked by Aminata.")
        self.w(3, "edit-log.csv", "change,reason\n" + "".join(f"c{i},r\n" for i in range(5)))
        self.assertTrue(A.ai_w03_m1().passed, A.ai_w03_m1().render())
        self.w(3, "citations-checked.csv", "n,verdict,evidence\n" + "".join(f"{n},{v},quoted the page\n" for n, _, _, v in A.CITES))
        self.assertTrue(A.ai_w03_m2().passed, A.ai_w03_m2().render())
        ref = A.data_answers()
        self.w(3, "data-check.csv", "question,ai_value,correct_value,ai_was_right\n" + "".join(
            f"{i}. {k.replace('_', ' ')},x,{v},no\n" for i, (k, v) in enumerate(ref.items(), 1)))
        self.w(3, "data-method.md", "SUMIF and COUNTIF formulas")
        self.assertTrue(A.ai_w03_m3().passed, A.ai_w03_m3().render())

    def test_week4(self):
        self.w(4, "snippets-classified.csv", "id,decision,reason\n" + "".join(f"{i},{d},why\n" for i, _, d in A.SNIPPETS))
        self.w(4, "complaint-redacted.md", "Complaint 2027-03-14 from [CUSTOMER]. Parcel KFL-88213 arrived 3 days late and wet. Refund SLE 450.")
        self.assertTrue(A.ai_w04_m1().passed, A.ai_w04_m1().render())
        rate, ratio = A.fairness()
        self.w(4, "fairness-check.md", f"Freetown {rate['Freetown'] * 100:.1f}%, Provinces {rate['Provinces'] * 100:.1f}%. Ratio {ratio:.2f}, "
               "below the four-fifths (0.8) rule: possible adverse impact. Pause the tool; human review of every decision.")
        self.assertTrue(A.ai_w04_m2().passed, A.ai_w04_m2().render())
        body = " ".join(["word"] * 400)
        self.w(4, "proposal.md", "".join(f"## {h}\n{body if h == 'Proposal' else 'x'}\n" for h in
               ("Summary", "Problem", "Proposal", "Costs and risks", "Next steps", "How AI was used")))
        self.w(4, "proposal-claims.csv", "claim,source,checked\n" + "".join(f"c{i},kfl-facts.md,yes\n" for i in range(8)))
        self.w(4, "prompt-log.md", "prompts")
        self.assertTrue(A.ai_w04_m3().passed, A.ai_w04_m3().render())


if __name__ == "__main__":
    unittest.main()
