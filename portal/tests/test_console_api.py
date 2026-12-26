"""The endpoints behind the Console's features: right people, right data, and a reason for every refusal."""
import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from students import vault
from students.models import (AccountRemoval, Certificate, Cohort, Document, Enrolment, HelpThread, OutboxEmail, Student)
from students.moodle import WorkRefused

from .test_portal import KEY, make_user


@override_settings(FILE_KEY=KEY)
class ConsoleApiTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def setUp(self):
        self.u, self.s = make_user("ama@example.test")
        Enrolment.objects.create(student=self.s, course_id="online-safety", percent=40)

    def get(self, path, **q):
        return self.client.get("/internal/console/" + path, q, **self.H)

    def post(self, path, **b):
        return self.client.post("/internal/console/" + path, json.dumps(b), content_type="application/json", **self.H)

    def test_every_endpoint_is_closed_without_the_key(self):
        from lilportal.urls import urlpatterns
        paths = [str(p.pattern) for p in urlpatterns if str(p.pattern).startswith("internal/")]
        self.assertGreater(len(paths), 25)
        for p in paths:
            self.assertEqual(self.client.get("/" + p).status_code in (404, 405), True, p)
            self.assertIn(self.client.post("/" + p, "{}", content_type="application/json").status_code, (404, 405), p)
            self.assertIn(self.client.post("/" + p, "{}", content_type="application/json", HTTP_CF_CONNECTING_IP="1.2.3.4", **self.H).status_code, (404, 405), p)

    def test_bad_input_is_refused_not_a_crash(self):
        for p in ("cohort/save", "cohort/members", "help/reply", "document/verify", "certificate", "learner/course", "learner/remove"):
            for body in ("[]", "nope", "{}", '{"id": "x", "add": 5, "code": 7, "number": null}'):
                r = self.client.post("/internal/console/" + p, body, content_type="application/json", **self.H)
                self.assertIn(r.status_code, (400, 404, 409), (p, body))
        for p in ("cohort", "help/thread", "document", "document/file"):
            self.assertEqual(self.get(p, id="x").status_code, 404)

    def test_cohort_life(self):
        self.assertEqual(self.post("cohort/save", name="A", starts_on="2027-02-01", ends_on="2027-01-01").status_code, 400)
        self.assertEqual(self.post("cohort/save", name="A", path_id="no-such").status_code, 400)
        cid = self.post("cohort/save", name="Freetown Jan", path_id="foundations", starts_on="2027-01-10").json()["id"]
        r = self.post("cohort/members", id=cid, add=["AMA@example.test", self.s.student_number, "ghost@x.test", ""]).json()
        self.assertEqual((r["added"], r["unknown"]), (1, ["ghost@x.test"]))
        d = self.get("cohort", id=cid).json()
        self.assertEqual((d["members"], d["people"][0]["average"]), (1, 40))
        self.assertEqual(self.post("cohort/members", id=cid, remove=self.s.student_number).json()["removed"], 1)

    def test_partner_totals_never_name_anyone_and_hide_small_groups(self):
        c = Cohort.objects.create(name="C")
        self.post("cohort/members", id=c.pk, add=[self.s.student_number])
        r = self.get("totals", cohorts=str(c.pk))
        self.assertNotContains(r, "ama@")
        self.assertNotContains(r, self.s.student_number)
        self.assertEqual(r.json()["all"], {"learners": None, "hidden": True})
        for i in range(5):
            _, s = make_user(f"l{i}@example.test")
            self.post("cohort/members", id=c.pk, add=[s.student_number])
        r = self.get("totals", cohorts=str(c.pk)).json()["all"]
        self.assertEqual((r["learners"], r["enrolments"]), (6, 1))
        self.assertEqual(self.get("totals", cohorts="").json()["all"]["learners"], 0)

    def test_help_answer_reaches_the_learner(self):
        t = HelpThread.objects.create(student=self.s, subject="Stuck", course_id="online-safety")
        t.replies.create(author_email="ama@example.test", body="How?")
        self.assertEqual(self.get("help", status="open", courses="networking").json()["total"], 0)
        self.assertEqual(self.get("help", status="open", courses="online-safety").json()["total"], 1)
        self.assertEqual(self.post("help/reply", id=t.pk, body=" ").status_code, 400)
        self.post("help/reply", id=t.pk, body="Try step 2 again.", by="tom@x.test", name="Tom")
        self.assertEqual(self.get("help/thread", id=t.pk).json()["status"], "answered")
        self.assertIn("Try step 2", OutboxEmail.objects.get(to="ama@example.test").body)
        self.client.force_login(self.u)
        self.assertContains(self.client.get(f"/help/{t.pk}/"), "Try step 2")
        self.client.logout()
        self.post("help/reply", id=t.pk, close=True, by="tom@x.test")
        self.assertEqual(self.get("help", status="closed").json()["total"], 1)

    def _doc(self):
        stored, digest = vault.store(b"%PDF-1.4 x")
        return Document.objects.create(student=self.s, kind="degree", title="BSc", original_name="b.pdf", content_type="application/pdf",
                                       size=10, sha256=digest, stored_name=stored)

    def test_documents(self):
        d = self._doc()
        self.assertEqual(self.get("documents", status="waiting", courses="networking").json()["total"], 0)
        self.assertEqual(self.get("documents", status="waiting").json()["total"], 1)
        self.assertEqual(self.get("document/file", id=d.pk, by="x@x.test").content, b"%PDF-1.4 x")
        self.assertTrue(self.s.auditevent_set.filter(action="document_viewed_by_staff", actor="x@x.test").exists())
        self.post("document/verify", id=d.pk, verified=True, by="x@x.test")
        self.assertEqual(self.get("documents", status="waiting").json()["total"], 0)

    def test_certificate_needs_a_reason_and_can_come_back(self):
        c = Certificate.objects.create(student=self.s, kind="participation", subject_type="course", subject_id="online-safety", subject_title="OS", recipient_name="Ama")
        self.assertEqual(self.post("certificate", code=c.code, revoke=True).status_code, 400)
        self.post("certificate", code=c.code, revoke=True, reason="Issued by mistake", by="o@x.test")
        self.assertContains(self.client.get(f"/verify/{c.code}/"), "Issued by mistake")
        self.assertTrue(self.post("certificate", code=c.code, revoke=False).json()["valid"])

    def test_course_only_changes_when_moodle_did(self):
        with mock.patch("students.moodle.act", side_effect=WorkRefused("no Moodle account")):
            r = self.post("learner/course", number=self.s.student_number, course="networking", on=True)
        self.assertEqual((r.status_code, r.json()["error"]), (409, "no Moodle account"))
        self.assertFalse(self.s.enrolments.filter(course_id="networking").exists())
        with mock.patch("students.moodle.act") as act:
            self.post("learner/course", number=self.s.student_number, course="networking", on=True)
            self.assertTrue(self.s.enrolments.filter(course_id="networking").exists())
            self.post("learner/course", number=self.s.student_number, course="networking", on=False)
        self.assertFalse(self.s.enrolments.filter(course_id="networking").exists())
        self.assertEqual(act.call_count, 2)

    def test_removal_only_on_request_and_certificates_survive(self):
        d = self._doc()
        c = Certificate.objects.create(student=self.s, kind="participation", subject_type="course", subject_id="online-safety", subject_title="OS", recipient_name="Ama K")
        badge = self.client.get(f"/verify/{c.code}/badge.json").json()["recipient"]
        n = self.s.student_number
        with mock.patch("students.moodle.act") as act:
            self.assertEqual(self.post("learner/remove", number=n).status_code, 409)
            act.assert_not_called()
        self.s.deletion_requested_at = timezone.now()
        self.s.save()
        self.assertEqual(len(self.get("removals").json()["requests"]), 1)
        with mock.patch("students.moodle.act", side_effect=WorkRefused("Moodle is away")):
            self.assertEqual(self.post("learner/remove", number=n).status_code, 409)
        self.assertTrue(Student.objects.filter(student_number=n).exists())
        with mock.patch("students.moodle.act") as act:
            self.assertEqual(self.post("learner/remove", number=n, by="o@x.test").status_code, 200)
        act.assert_called_once_with("forget", email="ama@example.test")
        self.assertFalse(get_user_model().objects.filter(email="ama@example.test").exists())
        with self.assertRaises(Exception):
            vault.load(d.stored_name)
        self.assertContains(self.client.get(f"/verify/{c.code}/"), "Ama K")
        self.assertEqual(self.client.get(f"/certificates/{c.code}.pdf").status_code, 200)
        self.assertEqual(self.client.get(f"/verify/{c.code}/badge.json").json()["recipient"], badge)
        from io import StringIO
        out = StringIO()
        call_command("account_removals", stdout=out)
        self.assertEqual(out.getvalue().strip(), "ama@example.test")
        call_command("account_removals", done="ama@example.test", stdout=StringIO())
        self.assertEqual(AccountRemoval.objects.get().email, "")

    def test_request_can_be_withdrawn(self):
        self.s.deletion_requested_at = timezone.now()
        self.s.save()
        self.assertTrue(self.post("learner/remove", number=self.s.student_number, keep=True).json()["kept"])
        self.s.refresh_from_db()
        self.assertIsNone(self.s.deletion_requested_at)

    def test_figures_can_be_limited_to_courses(self):
        _, other = make_user("kofi@example.test")
        Enrolment.objects.create(student=other, course_id="networking")
        self.assertEqual(self.get("overview").json()["learners"], 2)
        self.assertEqual(self.get("overview", courses="networking").json()["learners"], 1)
        a = self.get("analytics", courses="networking").json()
        self.assertEqual(([c["course"] for c in a["by_course"]], a["cohorts"], a["by_country"]), (["networking"], [], []))
        self.assertEqual(len(self.get("analytics").json()["by_course"]), 2)
