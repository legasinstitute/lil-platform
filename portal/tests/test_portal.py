import io
import json
from datetime import date

from cryptography.fernet import Fernet
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from django.conf import settings
from PIL import Image

from students.auth import LilOIDCBackend
from students.models import AuditEvent, Document, Enrolment, PathEnrolment, Student

KEY = Fernet.generate_key().decode()


def make_user(email="ama@example.test", staff=False, onboarded=True):
    U = get_user_model()
    u = U.objects.create_user(username="sub-" + email, email=email, is_staff=staff)
    s = Student.objects.create(user=u, sub="sub-" + email, first_name="Ama", last_name="Kamara")
    if onboarded:
        from django.utils import timezone
        s.onboarded_at = timezone.now()
        s.date_of_birth = date(2000, 1, 1)
        s.education_level = "sss"
        s.goal = "first_job"
        s.save()
    return u, s


def png_bytes():
    out = io.BytesIO()
    Image.new("RGB", (40, 30), (14, 107, 102)).save(out, format="PNG")
    return out.getvalue()


ONBOARD = {"first_name": "Fatmata", "last_name": "Sesay", "country": "Sierra Leone", "city": "Freetown",
           "date_of_birth": "2001-05-04", "education_level": "sss", "employment": "seeking", "goal": "first_job",
           "hours_per_week": "5", "device": "phone", "accept_terms": "on", "accept_privacy": "on"}


@override_settings(FILE_KEY=KEY)
class PortalTests(TestCase):
    def test_anonymous_home_offers_signup_and_login(self):
        r = self.client.get("/")
        self.assertContains(r, "Create your free account")
        self.assertContains(r, "/login/")

    def test_signup_offers_google_and_email(self):
        r = self.client.get("/signup/")
        self.assertContains(r, "Continue with Google")
        self.assertContains(r, "/signup/email/")

    def test_signup_clears_unfinished_flow(self):
        r = self.client.get("/signup/email/")
        self.assertTrue(r["Location"].startswith("https://id.legasinstitute.com/flows/-/cancel/?next="))

    def test_protected_pages_need_login(self):
        for url in ("/dashboard/", "/courses/", "/paths/", "/paths/foundations/", "/documents/", "/me/", "/onboarding/"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertIn("/login/", r["Location"])

    def test_new_learner_must_onboard_first(self):
        u, s = make_user(onboarded=False)
        self.client.force_login(u)
        self.assertRedirects(self.client.get("/dashboard/"), "/onboarding/")
        self.assertRedirects(self.client.get("/courses/"), "/onboarding/")
        r = self.client.post("/courses/it-support/start/")
        self.assertRedirects(r, "/onboarding/", fetch_redirect_response=False)

    def test_onboarding_saves_and_records_consent(self):
        u, s = make_user(onboarded=False)
        self.client.force_login(u)
        r = self.client.post("/onboarding/", ONBOARD)
        self.assertRedirects(r, "/dashboard/")
        s.refresh_from_db()
        self.assertTrue(s.onboarded)
        self.assertIsNotNone(s.accepted_terms_at)
        self.assertEqual(s.last_name, "Sesay")
        self.assertTrue(s.student_number.startswith("LIL-"))
        self.assertContains(self.client.get("/dashboard/"), s.student_number)

    def test_onboarding_rejects_under_17_and_missing_consent(self):
        u, s = make_user(onboarded=False)
        self.client.force_login(u)
        young = dict(ONBOARD, date_of_birth=f"{date.today().year - 15}-01-01")
        self.assertContains(self.client.post("/onboarding/", young), "17 and over")
        noconsent = {k: v for k, v in ONBOARD.items() if k != "accept_terms"}
        r = self.client.post("/onboarding/", noconsent)
        self.assertEqual(r.status_code, 200)
        s.refresh_from_db()
        self.assertFalse(s.onboarded)

    def test_start_needs_setup_confirmation_then_goes_to_moodle(self):
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.get("/courses/digital-essentials/")
        self.assertContains(r, "set up your computer")
        self.assertContains(r, "lil-labkit-windows-x64.zip")
        self.assertContains(r, "lil-check setup-check digital-essentials")
        r = self.client.post("/courses/digital-essentials/start/")
        self.assertRedirects(r, "/courses/digital-essentials/", fetch_redirect_response=False)
        r = self.client.post("/courses/digital-essentials/start/", {"ready": "1"})
        self.assertTrue(r["Location"].startswith("https://learn.legasinstitute.com/lil/start.php?wantsurl="))
        self.assertIn("enrol.php%3Fcourse%3Ddigital-essentials", r["Location"])
        self.assertIsNotNone(Enrolment.objects.get(student=s, course_id="digital-essentials").setup_confirmed_at)
        self.assertEqual(self.client.post("/courses/not-a-course/start/").status_code, 404)
        self.assertEqual(self.client.get("/courses/it-support/start/").status_code, 405)

    def test_foundations_courses_go_in_order(self):
        from django.utils import timezone
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.post("/courses/online-safety/start/", {"ready": "1"})
        self.assertRedirects(r, "/courses/online-safety/", fetch_redirect_response=False)
        self.assertContains(self.client.get("/courses/online-safety/"), "Complete Digital Essentials first")
        Enrolment.objects.create(student=s, course_id="digital-essentials", percent=100, completed_at=timezone.now())
        self.assertIn("learn.legasinstitute.com", self.client.post("/courses/online-safety/start/", {"ready": "1"})["Location"])

    def test_career_path_must_be_joined_and_opens_after_foundations(self):
        from django.utils import timezone
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.post("/courses/it-support/start/", {"ready": "1"})
        self.assertRedirects(r, "/courses/it-support/", fetch_redirect_response=False)
        self.assertContains(self.client.get("/courses/it-support/"), "Join the IT Support path")
        r = self.client.post("/paths/it-support/join/")
        self.assertRedirects(r, "/paths/it-support/", fetch_redirect_response=False)
        self.assertTrue(PathEnrolment.objects.filter(student=s, path_id="it-support").exists())
        self.assertContains(self.client.get("/courses/it-support/"), "Finish the Foundations path first")
        self.assertFalse(Enrolment.objects.filter(course_id="it-support").exists())
        for cid in ("digital-essentials", "online-safety", "ai-for-everyone", "productivity-office"):
            Enrolment.objects.create(student=s, course_id=cid, percent=100, completed_at=timezone.now())
        self.assertIn("learn.legasinstitute.com", self.client.post("/courses/it-support/start/", {"ready": "1"})["Location"])
        # Security Operations path: Computing Core first, then Security Operations.
        self.client.post("/paths/security-operations/join/")
        r = self.client.post("/courses/security-operations/start/", {"ready": "1"})
        self.assertRedirects(r, "/courses/security-operations/", fetch_redirect_response=False)
        self.assertContains(self.client.get("/courses/security-operations/"), "Complete Computing Core first")
        self.assertIn("learn.legasinstitute.com", self.client.post("/courses/computing-core/start/", {"ready": "1"})["Location"])

    def test_paths_pages(self):
        u, s = make_user()
        self.client.force_login(u)
        self.assertRedirects(self.client.get("/courses/"), "/paths/")
        r = self.client.get("/paths/")
        for text in ("Digital Foundations", "Security Operations", "Offensive Security", "Cybersecurity"):
            self.assertContains(r, text)
        r = self.client.get("/paths/foundations/")
        self.assertContains(r, "Courses, in order")
        self.assertNotContains(r, "Join this path")  # everyone is in Foundations
        # Every path is now open (none "coming"): it-project-product is an open, joinable path.
        r = self.client.get("/paths/it-project-product/")
        self.assertContains(r, "Courses, in order")
        self.assertContains(r, "Join this path")
        self.assertNotContains(r, "being written")
        self.client.post("/paths/it-project-product/join/")
        self.assertTrue(PathEnrolment.objects.filter(path_id="it-project-product").exists())
        self.client.post("/paths/it-project-product/leave/")
        self.assertFalse(PathEnrolment.objects.filter(path_id="it-project-product").exists())
        self.client.post("/paths/data-analysis/join/")
        self.client.post("/paths/data-analysis/leave/")
        self.assertFalse(PathEnrolment.objects.filter(path_id="data-analysis").exists())
        self.assertEqual(self.client.get("/paths/nope/").status_code, 404)
        self.assertRedirects(self.client.get("/go/path/data-analysis/"), "/paths/data-analysis/", fetch_redirect_response=False)

    def test_every_course_belongs_to_a_path(self):
        from students import catalogue
        ids = {cid for p in catalogue.all_paths() for cid in p["courses"]}
        self.assertEqual(ids, {c["id"] for c in catalogue.courses()})
        self.assertEqual(len(catalogue.all_paths()), 25)

    def test_staff_exemption_skips_foundations(self):
        u, s = make_user()
        s.foundations_exempt = True; s.save()
        self.client.force_login(u)
        PathEnrolment.objects.create(student=s, path_id="grc-privacy")
        self.assertIn("learn.legasinstitute.com", self.client.post("/courses/grc-privacy/start/", {"ready": "1"})["Location"])

    def test_moodle_reports_progress_and_asks_permission(self):
        u, s = make_user()
        H = {"HTTP_X_LIL_KEY": "test-internal"}
        body = json.dumps({"items": [{"email": "ama@example.test", "course": "online-safety", "percent": 100},
                                     {"email": "ama@example.test", "course": "digital-essentials", "percent": 100},
                                     {"email": "ama@example.test", "course": "ai-for-everyone", "percent": 40}]})
        self.assertEqual(self.client.post("/internal/progress", body, content_type="application/json").status_code, 404)
        r = self.client.post("/internal/progress", body, content_type="application/json", **H)
        self.assertEqual(r.json()["updated"], 3)
        self.assertIsNotNone(Enrolment.objects.get(course_id="online-safety").completed_at)
        self.assertIsNone(Enrolment.objects.get(course_id="ai-for-everyone").completed_at)
        d = self.client.get("/internal/may-start?email=ama@example.test&course=data-analysis", **H).json()
        self.assertFalse(d["allowed"])
        self.assertIn("Join the Data Analysis path", d["reason"])
        PathEnrolment.objects.create(student=s, path_id="data-analysis")
        d = self.client.get("/internal/may-start?email=ama@example.test&course=data-analysis", **H).json()
        self.assertIn("Foundations", d["reason"])
        d = self.client.get("/internal/may-start?email=ama@example.test&course=online-safety", **H).json()
        self.assertTrue(d["allowed"])
        Enrolment.objects.filter(course_id="ai-for-everyone").update(percent=100, completed_at=Enrolment.objects.get(course_id="online-safety").completed_at)
        d = self.client.get("/internal/may-start?email=ama@example.test&course=productivity-office", **H).json()
        self.assertFalse(d["allowed"])  # allowed by the path, but computer setup comes first
        self.assertIn("/courses/productivity-office/", d["where"])
        self.assertIn("Set up", d["reason"])

    def test_course_link_from_website_resumes_after_onboarding(self):
        self.assertIn("/login/", self.client.get("/go/data-analysis/")["Location"])
        u, s = make_user(onboarded=False)
        self.client.force_login(u)
        self.assertRedirects(self.client.get("/go/data-analysis/"), "/onboarding/")
        r = self.client.post("/onboarding/", ONBOARD)
        self.assertRedirects(r, "/courses/data-analysis/", fetch_redirect_response=False)

    def test_path_link_from_website_resumes_after_onboarding(self):
        u, s = make_user("b@example.test", onboarded=False)
        self.client.force_login(u)
        self.assertRedirects(self.client.get("/go/path/grc-privacy/"), "/onboarding/")
        r = self.client.post("/onboarding/", ONBOARD)
        self.assertRedirects(r, "/paths/grc-privacy/", fetch_redirect_response=False)

    def test_recommendations_are_open_career_paths(self):
        from students.catalogue import recommend_paths
        u, s = make_user()
        s.interests = "cybersecurity"; s.save()
        ids = [p["id"] for p, _ in recommend_paths(s)]
        self.assertEqual(ids[:2], ["security-operations", "grc-privacy"])
        self.assertNotIn("offensive-security", ids)
        self.assertNotIn("security-operations", [p["id"] for p, _ in recommend_paths(s, {"security-operations"})])

    def test_dashboard_shows_paths(self):
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.get("/dashboard/")
        self.assertContains(r, "Digital Foundations")
        self.assertContains(r, "Start Digital Essentials")
        self.assertContains(r, "My career paths")
        self.assertContains(r, "Suggested paths for you")

    def test_document_upload_is_encrypted_and_cleaned(self):
        u, s = make_user()
        self.client.force_login(u)
        f = SimpleUploadedFile("photo.png", png_bytes(), content_type="image/png")
        r = self.client.post("/documents/", {"kind": "wassce", "title": "WASSCE 2020", "year": 2020, "file": f})
        self.assertRedirects(r, "/documents/")
        d = Document.objects.get(student=s)
        self.assertEqual(d.content_type, "image/jpeg")
        from django.conf import settings
        raw = (settings.MEDIA_ROOT / "documents" / d.stored_name).read_bytes()
        self.assertNotIn(b"JFIF", raw[:64])  # stored encrypted
        r = self.client.get(f"/documents/{d.pk}/")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.content.startswith(b"\xff\xd8\xff"))
        self.assertIn("attachment", r["Content-Disposition"])

    def test_document_rejects_fake_and_active_files(self):
        u, s = make_user()
        self.client.force_login(u)
        fake = SimpleUploadedFile("cv.pdf", b"<html><script>alert(1)</script>", content_type="application/pdf")
        self.assertContains(self.client.post("/documents/", {"kind": "other", "title": "x", "file": fake}), "Upload a PDF, JPG or PNG")
        self.assertFalse(Document.objects.exists())

    def test_other_learners_cannot_open_documents_staff_are_audited(self):
        u, s = make_user()
        self.client.force_login(u)
        self.client.post("/documents/", {"kind": "degree", "title": "BSc", "file": SimpleUploadedFile("d.png", png_bytes())})
        d = Document.objects.get()
        other, _ = make_user("other@example.test")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/documents/{d.pk}/").status_code, 404)
        self.assertEqual(self.client.post(f"/documents/{d.pk}/delete/").status_code, 404)
        staff, _ = make_user("staff@example.test", staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(f"/documents/{d.pk}/").status_code, 200)
        self.assertTrue(AuditEvent.objects.filter(action="document_viewed_by_staff", student=s).exists())

    def test_learner_can_delete_document_and_request_account_deletion(self):
        u, s = make_user()
        self.client.force_login(u)
        self.client.post("/documents/", {"kind": "degree", "title": "BSc", "file": SimpleUploadedFile("d.png", png_bytes())})
        d = Document.objects.get()
        self.client.post(f"/documents/{d.pk}/delete/")
        self.assertFalse(Document.objects.exists())
        self.client.post("/me/delete/")
        s.refresh_from_db()
        self.assertIsNotNone(s.deletion_requested_at)

    def test_data_export(self):
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.get("/me/data/")
        data = json.loads(r.content)
        self.assertEqual(data["student_number"], s.student_number)
        self.assertNotIn("sub", data["profile"])

    def test_internal_api_needs_key_and_is_never_public(self):
        u, s = make_user()
        url = "/internal/learner?email=AMA@example.test"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(url, HTTP_X_LIL_KEY="wrong").status_code, 404)
        self.assertEqual(self.client.get(url, HTTP_X_LIL_KEY="test-internal", HTTP_CF_CONNECTING_IP="1.2.3.4").status_code, 404)
        r = self.client.get(url, HTTP_X_LIL_KEY="test-internal")
        self.assertEqual(r.json()["onboarded"], True)
        self.assertEqual(r.json()["last_name"], "Kamara")

    def test_whoami_for_the_public_website(self):
        r = self.client.get("/api/whoami", HTTP_ORIGIN="https://legasinstitute.com")
        self.assertEqual(r.json(), {"signed_in": False, "name": "", "onboarded": False})
        self.assertEqual(r["Access-Control-Allow-Origin"], "https://legasinstitute.com")
        self.assertEqual(r["Access-Control-Allow-Credentials"], "true")
        self.assertNotIn("Access-Control-Allow-Origin", self.client.get("/api/whoami", HTTP_ORIGIN="https://evil.example").headers)
        u, s = make_user()
        self.client.force_login(u)
        d = self.client.get("/api/whoami", HTTP_ORIGIN="https://www.legasinstitute.com").json()
        self.assertEqual(d, {"signed_in": True, "name": "Ama", "onboarded": True})

    def test_signed_in_logo_stays_in_the_portal_and_session_rolls(self):
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.get("/dashboard/")
        self.assertContains(r, '<a class="brand" href="/">')
        self.assertIn("lil_portal", r.cookies)  # session refreshed on every visit (14 days of inactivity)

    def test_onboarding_defaults_country_and_shows_error_summary(self):
        u, s = make_user(onboarded=False)
        self.client.force_login(u)
        self.assertContains(self.client.get("/onboarding/"), '<option value="Sierra Leone" selected>')
        r = self.client.post("/onboarding/", {"first_name": "A"})
        self.assertContains(r, 'class="error-summary"')
        self.assertContains(r, 'href="#id_last_name"')

    def test_security_headers(self):
        r = self.client.get("/")
        self.assertIn("default-src 'self'", r["Content-Security-Policy"])
        self.assertEqual(r["X-Frame-Options"], "DENY")

    def test_logout_ends_portal_moodle_and_account_sessions(self):
        u, s = make_user()
        self.client.force_login(u)
        session = self.client.session
        session["oidc_id_token"] = "tok"
        session.save()
        r = self.client.post("/logout/")
        self.assertTrue(r["Location"].startswith("https://learn.legasinstitute.com/lil/logout.php?return="))
        self.assertIn("end-session", r["Location"])
        self.assertIn("id_token_hint%3Dtok", r["Location"])
        self.assertRedirects(self.client.get("/dashboard/"), "/login/?next=/dashboard/", fetch_redirect_response=False)
        r = self.client.get("/logout/")  # from Moodle's own Log out, already signed out here
        self.assertIn("%2Fflows%2F-%2Fdefault%2Finvalidation%2F", r["Location"])


class StaticBuildTests(TestCase):
    def test_every_template_static_reference_exists(self):
        import re
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent / "students"
        refs = set()
        for t in (root / "templates").rglob("*.html"):
            refs |= set(re.findall(r"{% static '([^']+)' %}", t.read_text()))
        for r in refs:
            self.assertTrue((root / "static" / r).exists(), r)


class BackendTests(TestCase):
    def test_learner_and_staff_flags(self):
        b = LilOIDCBackend()
        learner = b.create_user({"sub": "abc", "email": "l@example.test", "name": "Musa Conteh", "groups": ["lil-learner"]})
        self.assertFalse(learner.is_staff)
        self.assertEqual(learner.student.last_name, "Conteh")
        tutor = b.create_user({"sub": "t1", "email": "t@example.test", "groups": ["lil-tutor"]})
        self.assertTrue(tutor.is_staff)
        self.assertFalse(tutor.is_superuser)
        self.assertTrue(tutor.has_perm("students.view_student"))
        admin = b.create_user({"sub": "a1", "email": "a@example.test", "groups": ["lil-admin"]})
        self.assertTrue(admin.is_superuser)
        b.update_user(tutor, {"sub": "t1", "email": "t@example.test", "groups": ["lil-learner"]})
        self.assertFalse(tutor.is_staff)  # losing the group removes staff access on next sign-in


class TaskCodeTests(TestCase):
    def test_same_code_as_lil_check(self):
        from students.labkeys import task_code
        self.assertEqual(task_code("ABCD-EFGH-2345-WXYZ", "cc-w01-m2"), "TASK-DM6CF-VNHV3")

    def test_internal_verify(self):
        from unittest import mock
        from students import labkeys
        u, s = make_user()
        H = {"HTTP_X_LIL_KEY": settings.INTERNAL_KEY}
        code = labkeys.task_code(labkeys.lab_key(s), "cc-w01-m2")
        with mock.patch("students.catalogue.task_check", return_value="cc-w01-m2"):
            ok = self.client.post("/internal/task-verify", {"email": u.email, "task": "x-task", "code": code.lower()}, content_type="application/json", **H).json()
            bad = self.client.post("/internal/task-verify", {"email": u.email, "task": "x-task", "code": "TASK-AAAAA-AAAAA"}, content_type="application/json", **H).json()
        self.assertTrue(ok["ok"])
        self.assertFalse(bad["ok"])
        self.assertIn("lil-check cc-w01-m2", bad["reason"])
        self.assertEqual(self.client.post("/internal/task-verify", {}, content_type="application/json").status_code, 404)
        self.client.force_login(u)
        self.assertContains(self.client.get("/courses/digital-essentials/"), "lil-check login " + labkeys.lab_key(s))



@override_settings(FILE_KEY=KEY)
class CertificateTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def _complete(self, email, course, percent=100):
        body = json.dumps({"items": [{"email": email, "course": course, "percent": percent}]})
        return self.client.post("/internal/progress", body, content_type="application/json", **self.H)

    def test_completing_a_course_issues_participation_certificate(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        self.assertEqual(cert.kind, "participation")
        self.assertEqual(cert.subject_type, "course")
        self.assertTrue(cert.code.startswith("LIL-"))
        self.assertTrue(cert.valid)
        self.assertTrue(AuditEvent.objects.filter(action="certificate_issued", student=s).exists())

    def test_issuance_is_idempotent(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        self._complete("ama@example.test", "online-safety")  # re-report same completion
        self.assertEqual(s.certificates.filter(subject_id="online-safety").count(), 1)

    def test_finishing_a_whole_path_issues_completion_certificate(self):
        u, s = make_user()
        for c in ["digital-essentials", "online-safety", "ai-for-everyone", "productivity-office"]:
            self._complete("ama@example.test", c)
        self.assertEqual(s.certificates.filter(kind="participation").count(), 4)
        comp = s.certificates.get(kind="completion")
        self.assertEqual(comp.subject_type, "path")
        self.assertEqual(comp.subject_id, "foundations")

    def test_public_verify_page_confirms_a_genuine_certificate(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        r = self.client.get(f"/verify/{cert.code}/")  # no auth
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Genuine certificate")
        self.assertContains(r, cert.recipient_name)

    def test_verify_unknown_code_reports_not_found(self):
        r = self.client.get("/verify/LIL-0000-0000-0000/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "No certificate found")

    def test_verify_json_endpoint(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        d = self.client.get(f"/verify/{cert.code}.json").json()
        self.assertTrue(d["valid"])
        self.assertEqual(d["code"], cert.code)
        self.assertEqual(self.client.get("/verify/LIL-0000-0000-0000.json").status_code, 404)

    def test_certificate_pdf_renders(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        r = self.client.get(f"/certificates/{cert.code}.pdf")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertTrue(r.content.startswith(b"%PDF"))

    def test_open_badges_assertion_and_issuer(self):
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        a = self.client.get(f"/verify/{cert.code}/badge.json").json()
        self.assertEqual(a["type"], "Assertion")
        self.assertEqual(a["verification"]["type"], "HostedBadge")
        self.assertTrue(a["recipient"]["hashed"])
        self.assertNotIn("ama@example.test", json.dumps(a))  # email is hashed, never in the clear
        self.assertEqual(self.client.get("/badges/issuer.json").json()["type"], "Issuer")

    def test_revoked_certificate_shows_as_revoked(self):
        from django.utils import timezone
        u, s = make_user()
        self._complete("ama@example.test", "online-safety")
        cert = s.certificates.get(subject_id="online-safety")
        cert.revoked_at = timezone.now()
        cert.revoked_reason = "issued in error"
        cert.save()
        r = self.client.get(f"/verify/{cert.code}/")
        self.assertContains(r, "revoked")
        self.assertFalse(self.client.get(f"/verify/{cert.code}.json").json()["valid"])
        self.assertTrue(self.client.get(f"/verify/{cert.code}/badge.json").json()["revoked"])


@override_settings(FILE_KEY=KEY)
class EventTests(TestCase):
    def _event(self, **kw):
        from django.utils import timezone
        from datetime import timedelta
        from students.models import Event
        d = dict(title="Intro clinic", kind="clinic", scope="all",
                 starts_at=timezone.now() + timedelta(days=1), duration_minutes=60,
                 host_name="Roland", join_url="https://meet.jit.si/lil-intro")
        d.update(kw)
        return Event.objects.create(**d)

    def test_all_scope_event_is_visible_and_listed(self):
        u, s = make_user()
        self._event()
        self.client.force_login(u)
        r = self.client.get("/events/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Intro clinic")

    def test_course_scoped_event_only_shows_to_enrolled(self):
        from students.models import Event
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        Enrolment.objects.create(student=sa, course_id="online-safety")
        self._event(scope="course", scope_id="online-safety", title="Safety office hours")
        self.client.force_login(ua)
        self.assertContains(self.client.get("/events/"), "Safety office hours")
        self.client.force_login(ub)
        self.assertNotContains(self.client.get("/events/"), "Safety office hours")

    def test_event_detail_hidden_from_out_of_scope_learner(self):
        ub, sb = make_user("b@example.test")
        e = self._event(scope="course", scope_id="online-safety")
        self.client.force_login(ub)
        self.assertEqual(self.client.get(f"/events/{e.pk}/").status_code, 404)

    def test_recording_shows_after_the_session(self):
        from django.utils import timezone
        from datetime import timedelta
        u, s = make_user()
        e = self._event(starts_at=timezone.now() - timedelta(days=2),
                        recording_url="https://youtu.be/xxxx", title="Past class")
        self.client.force_login(u)
        self.assertContains(self.client.get("/events/"), "Past class")  # in recordings
        self.assertContains(self.client.get(f"/events/{e.pk}/"), "Watch the recording")

    def test_calendar_feed_round_trip(self):
        from students import events as em
        u, s = make_user()
        self._event(title="Calendar class")
        token = em.feed_token(s)
        r = self.client.get(f"/calendar/{token}.ics")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "text/calendar; charset=utf-8")
        body = r.content.decode()
        self.assertIn("BEGIN:VCALENDAR", body)
        self.assertIn("SUMMARY:Calendar class", body)
        self.assertIn("meet.jit.si", body)

    def test_calendar_feed_rejects_bad_token(self):
        self.assertEqual(self.client.get("/calendar/not-a-real-token.ics").status_code, 404)

    def test_cancelled_event_marked_and_not_in_feed(self):
        from django.utils import timezone
        from students import events as em
        u, s = make_user()
        e = self._event(title="Dropped class")
        e.cancelled_at = timezone.now(); e.save()
        self.client.force_login(u)
        self.assertContains(self.client.get("/events/"), "Cancelled")
        self.assertNotIn("Dropped class", self.client.get(f"/calendar/{em.feed_token(s)}.ics").content.decode())


@override_settings(FILE_KEY=KEY)
class TutorTests(TestCase):
    def _tutor(self, email="tutor@example.test", name="Roland Koroma", **asg):
        U = get_user_model()
        from students.models import Tutor, TutorAssignment
        u = U.objects.create_user(username="t-" + email, email=email, is_staff=True)
        t = Tutor.objects.create(user=u, name=name, headline="Security engineer",
                                 contact="#help channel")
        for scope, sid in asg.items():
            TutorAssignment.objects.create(tutor=t, scope=scope, scope_id=sid)
        return t

    def test_tutor_shows_on_assigned_course_page(self):
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety")
        self._tutor(course="online-safety")
        self.client.force_login(u)
        r = self.client.get("/courses/online-safety/")
        self.assertContains(r, "Roland Koroma")
        self.assertContains(r, "Your tutor for this course")

    def test_path_tutor_covers_its_courses(self):
        # A tutor assigned to the Foundations path shows on a Foundations course.
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety")
        self._tutor(path="foundations")
        self.client.force_login(u)
        self.assertContains(self.client.get("/courses/online-safety/"), "Roland Koroma")

    def test_inactive_tutor_hidden(self):
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety")
        t = self._tutor(course="online-safety")
        t.active = False; t.save()
        self.client.force_login(u)
        self.assertNotContains(self.client.get("/courses/online-safety/"), "Roland Koroma")

    def test_directory_lists_tutor_and_coverage(self):
        u, s = make_user()
        self._tutor(course="online-safety", path="foundations")
        self.client.force_login(u)
        r = self.client.get("/tutors/")
        self.assertContains(r, "Roland Koroma")
        self.assertContains(r, "Foundations path")

    def test_initials(self):
        t = self._tutor(name="Ada Lovelace")
        self.assertEqual(t.initials, "AL")


@override_settings(FILE_KEY=KEY)
class CohortTests(TestCase):
    def _cohort(self, student=None, name="Freetown — Jan 2026", **kw):
        from datetime import date
        from students.models import Cohort, CohortMembership
        c = Cohort.objects.create(name=name, path_id=kw.get("path_id", "foundations"),
                                  starts_on=date(2026, 1, 15), summary="Test cohort")
        if student:
            CohortMembership.objects.create(cohort=c, student=student)
        return c

    def test_dashboard_shows_cohort(self):
        u, s = make_user()
        self._cohort(student=s)
        self.client.force_login(u)
        r = self.client.get("/dashboard/")
        self.assertContains(r, "Freetown — Jan 2026")

    def test_cohort_page_lists_matemates_by_display_name_only(self):
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        sb.preferred_name = "Bello"; sb.save()
        c = self._cohort(student=sa)
        from students.models import CohortMembership
        CohortMembership.objects.create(cohort=c, student=sb)
        self.client.force_login(ua)
        r = self.client.get("/cohort/")
        self.assertContains(r, "Bello")
        self.assertNotContains(r, "b@example.test")  # no contact details leak

    def test_no_cohort_shows_friendly_message(self):
        u, s = make_user()
        self.client.force_login(u)
        r = self.client.get("/cohort/")
        self.assertContains(r, "not in a cohort yet")

    def test_cohort_scoped_event_visible_to_members_only(self):
        from django.utils import timezone
        from datetime import timedelta
        from students.models import Event
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        c = self._cohort(student=sa)
        Event.objects.create(title="Cohort standup", scope="cohort", scope_id=str(c.pk),
                             starts_at=timezone.now() + timedelta(days=1), join_url="https://meet.jit.si/x")
        self.client.force_login(ua)
        self.assertContains(self.client.get("/events/"), "Cohort standup")
        self.client.force_login(ub)
        self.assertNotContains(self.client.get("/events/"), "Cohort standup")


@override_settings(FILE_KEY=KEY)
class HelpDeskTests(TestCase):
    def test_learner_opens_a_question_and_sees_it(self):
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety")
        self.client.force_login(u)
        r = self.client.post("/help/", {"subject": "Stuck on setup", "course_id": "online-safety",
                                        "body": "The check command fails."}, follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Stuck on setup")
        from students.models import HelpThread
        t = HelpThread.objects.get()
        self.assertEqual(t.status, "open")
        self.assertEqual(t.replies.count(), 1)

    def test_thread_is_private_to_author(self):
        from students.models import HelpThread
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        t = HelpThread.objects.create(student=sa, subject="Private q")
        self.client.force_login(ub)
        self.assertEqual(self.client.get(f"/help/{t.pk}/").status_code, 404)

    def test_staff_sees_queue_and_can_reply(self):
        from students.models import HelpThread
        ul, sl = make_user("learner@example.test")
        us, ss = make_user("staff@example.test", staff=True)
        t = HelpThread.objects.create(student=sl, subject="Need help")
        t.replies.create(author_email="learner@example.test", body="halp", from_staff=False)
        # staff sees it in the queue
        self.client.force_login(us)
        self.assertContains(self.client.get("/help/"), "Need help")
        # staff replies -> status answered, reply flagged from_staff
        self.client.post(f"/help/{t.pk}/", {"body": "Try this fix."})
        t.refresh_from_db()
        self.assertEqual(t.status, "answered")
        self.assertTrue(t.replies.filter(from_staff=True).exists())
        # learner sees the staff reply
        self.client.force_login(ul)
        self.assertContains(self.client.get(f"/help/{t.pk}/"), "Try this fix.")

    def test_learner_can_close_their_thread(self):
        from students.models import HelpThread
        u, s = make_user()
        t = HelpThread.objects.create(student=s, subject="Done soon")
        self.client.force_login(u)
        self.client.post(f"/help/{t.pk}/", {"close": "1"})
        t.refresh_from_db()
        self.assertEqual(t.status, "closed")
        # closed thread hides the reply form
        self.assertNotContains(self.client.get(f"/help/{t.pk}/"), "Send reply")

    def test_non_staff_learner_has_no_queue(self):
        from students.models import HelpThread
        ul, sl = make_user("a@example.test")
        uo, so = make_user("b@example.test")
        HelpThread.objects.create(student=so, subject="Someone elses")
        self.client.force_login(ul)
        self.assertNotContains(self.client.get("/help/"), "Someone elses")


@override_settings(FILE_KEY=KEY)
class ConsoleInternalAPITests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def test_requires_key_and_refuses_via_tunnel(self):
        self.assertEqual(self.client.get("/internal/console/overview").status_code, 404)  # no key
        # key present but a CF-Connecting-IP header (i.e. came via the tunnel) is refused
        self.assertEqual(self.client.get("/internal/console/overview", HTTP_CF_CONNECTING_IP="1.2.3.4",
                                         **self.H).status_code, 404)

    def test_overview_counts(self):
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety", completed_at=None)
        r = self.client.get("/internal/console/overview", **self.H)
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["learners"], 1)
        self.assertEqual(d["enrolments"], 1)

    def test_learners_list_and_search(self):
        ua, sa = make_user("ama@example.test")
        ub, sb = make_user("bob@example.test")
        r = self.client.get("/internal/console/learners", **self.H).json()
        self.assertEqual(r["total"], 2)
        r2 = self.client.get("/internal/console/learners?q=bob", **self.H).json()
        self.assertEqual(r2["total"], 1)
        self.assertEqual(r2["learners"][0]["email"], "bob@example.test")

    def test_learner_detail(self):
        u, s = make_user()
        Enrolment.objects.create(student=s, course_id="online-safety", percent=50)
        r = self.client.get(f"/internal/console/learner?number={s.student_number}", **self.H)
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertTrue(d["found"])
        self.assertEqual(len(d["enrolments"]), 1)
        self.assertEqual(d["enrolments"][0]["percent"], 50)
        self.assertEqual(self.client.get("/internal/console/learner?number=NOPE", **self.H).status_code, 404)

    def test_exempt_toggle(self):
        u, s = make_user()
        body = json.dumps({"number": s.student_number, "exempt": True, "by": "legasinstitute@gmail.com"})
        r = self.client.post("/internal/console/exempt", body, content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 200)
        s.refresh_from_db()
        self.assertTrue(s.foundations_exempt)
        self.assertTrue(AuditEvent.objects.filter(action="foundations_exempted", student=s).exists())
        # turn off
        self.client.post("/internal/console/exempt", json.dumps({"number": s.student_number, "exempt": False}),
                         content_type="application/json", **self.H)
        s.refresh_from_db()
        self.assertFalse(s.foundations_exempt)

    def test_tutors_cohorts_events_endpoints(self):
        self.assertEqual(self.client.get("/internal/console/tutors", **self.H).status_code, 200)
        self.assertEqual(self.client.get("/internal/console/cohorts", **self.H).status_code, 200)
        self.assertEqual(self.client.get("/internal/console/events", **self.H).status_code, 200)


@override_settings(FILE_KEY=KEY)
class ConsoleEventMgmtTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def _save(self, **over):
        body = {"title": "Kickoff", "kind": "class", "scope": "all",
                "starts_at": "2099-03-01T10:00:00+00:00", "duration_minutes": 60}
        body.update(over)
        return self.client.post("/internal/console/event/save", json.dumps(body),
                                content_type="application/json", **self.H)

    def test_create_requires_key(self):
        self.assertEqual(self.client.post("/internal/console/event/save", "{}",
                         content_type="application/json").status_code, 404)

    def test_create_then_update_event(self):
        from students.models import Event
        r = self._save()
        self.assertEqual(r.status_code, 200)
        eid = r.json()["id"]
        self.assertTrue(r.json()["join_url"].startswith("https://meet.jit.si/LIL-"))
        r2 = self._save(id=eid, title="Kickoff v2")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(Event.objects.get(pk=eid).title, "Kickoff v2")
        self.assertEqual(Event.objects.count(), 1)

    def test_missing_fields_rejected(self):
        self.assertEqual(self._save(title="").status_code, 400)

    def test_cancel_event(self):
        from students.models import Event
        eid = self._save().json()["id"]
        r = self.client.post("/internal/console/event/cancel", json.dumps({"id": eid}),
                             content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 200)
        self.assertIsNotNone(Event.objects.get(pk=eid).cancelled_at)

    def test_broadcast_emails_scoped_learners(self):
        from django.core import mail
        u, s = make_user("ama@example.test")
        eid = self._save(scope="all").json()["id"]
        r = self.client.post("/internal/console/event/broadcast", json.dumps({"id": eid}),
                             content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["recipients"], 1)
        self.assertEqual(len(mail.outbox), 0)  # queued, so the request never waits for the mail server
        call_command("send_outbox")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Kickoff", mail.outbox[0].subject)

    def test_broadcast_course_scope_filters(self):
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        Enrolment.objects.create(student=sa, course_id="online-safety")
        eid = self._save(scope="course", scope_id="online-safety").json()["id"]
        r = self.client.post("/internal/console/event/broadcast", json.dumps({"id": eid}),
                             content_type="application/json", **self.H)
        self.assertEqual(r.json()["recipients"], 1)


@override_settings(FILE_KEY=KEY)
class ConsoleAnnouncementTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def _save(self, **over):
        body = {"title": "Welcome", "body": "Term starts Monday.", "scope": "all"}
        body.update(over)
        return self.client.post("/internal/console/announcement/save", json.dumps(body),
                                content_type="application/json", **self.H)

    def test_key_required(self):
        self.assertEqual(self.client.get("/internal/console/announcements").status_code, 404)

    def test_create_and_list(self):
        self.assertEqual(self._save().status_code, 200)
        r = self.client.get("/internal/console/announcements", **self.H).json()
        self.assertEqual(len(r["announcements"]), 1)
        self.assertEqual(r["announcements"][0]["status"], "draft")

    def test_missing_body_rejected(self):
        self.assertEqual(self._save(body="").status_code, 400)

    def test_broadcast_sends_and_marks_sent(self):
        from django.core import mail
        from students.models import Announcement
        make_user("ama@example.test")
        aid = self._save().json()["id"]
        r = self.client.post("/internal/console/announcement/broadcast", json.dumps({"id": aid}),
                             content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["recipients"], 1)
        self.assertEqual(len(mail.outbox), 0)  # queued, so the request never waits for the mail server
        call_command("send_outbox")
        self.assertEqual(len(mail.outbox), 1)
        a = Announcement.objects.get(pk=aid)
        self.assertEqual(a.status, "sent")
        self.assertEqual(a.recipients, 1)

    def test_sent_cannot_be_edited_or_resent(self):
        make_user("ama@example.test")
        aid = self._save().json()["id"]
        self.client.post("/internal/console/announcement/broadcast", json.dumps({"id": aid}),
                         content_type="application/json", **self.H)
        self.assertEqual(self._save(id=aid, title="x").status_code, 409)
        self.assertEqual(self.client.post("/internal/console/announcement/broadcast", json.dumps({"id": aid}),
                         content_type="application/json", **self.H).status_code, 409)


@override_settings(FILE_KEY=KEY)
class ConsoleTutorMgmtTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def _save_tutor(self, **over):
        body = {"name": "Mr Bah", "email": "bah@example.test", "headline": "Security engineer"}
        body.update(over)
        return self.client.post("/internal/console/tutor/save", json.dumps(body),
                                content_type="application/json", **self.H)

    def test_create_tutor_makes_user_and_profile(self):
        from students.models import Tutor
        r = self._save_tutor()
        self.assertEqual(r.status_code, 200)
        t = Tutor.objects.get(pk=r.json()["id"])
        self.assertEqual(t.user.email, "bah@example.test")
        self.assertEqual(t.name, "Mr Bah")

    def test_create_requires_name_email(self):
        self.assertEqual(self._save_tutor(name="").status_code, 400)

    def test_update_tutor(self):
        from students.models import Tutor
        tid = self._save_tutor().json()["id"]
        self._save_tutor(id=tid, name="Mr Bah Jr", active=False)
        t = Tutor.objects.get(pk=tid)
        self.assertEqual(t.name, "Mr Bah Jr")
        self.assertFalse(t.active)

    def test_assign_with_guide_then_list_shows_it(self):
        tid = self._save_tutor().json()["id"]
        r = self.client.post("/internal/console/tutor/assign", json.dumps({
            "tutor_id": tid, "scope": "course", "scope_id": "online-safety",
            "guide_kind": "recorded", "guide_url": "https://youtu.be/x"}),
            content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 200)
        data = self.client.get("/internal/console/tutors", **self.H).json()
        cover = data["tutors"][0]["covers"][0]
        self.assertEqual(cover["scope_id"], "online-safety")
        self.assertEqual(cover["guide_kind"], "recorded")

    def test_assign_validates(self):
        tid = self._save_tutor().json()["id"]
        self.assertEqual(self.client.post("/internal/console/tutor/assign", json.dumps(
            {"tutor_id": tid, "scope": "bad", "scope_id": "x"}),
            content_type="application/json", **self.H).status_code, 400)

    def test_unassign(self):
        from students.models import TutorAssignment
        tid = self._save_tutor().json()["id"]
        aid = self.client.post("/internal/console/tutor/assign", json.dumps({
            "tutor_id": tid, "scope": "path", "scope_id": "foundations"}),
            content_type="application/json", **self.H).json()["id"]
        r = self.client.post("/internal/console/tutor/unassign", json.dumps({"assignment_id": aid}),
                             content_type="application/json", **self.H)
        self.assertTrue(r.json()["ok"])
        self.assertFalse(TutorAssignment.objects.filter(pk=aid).exists())

    def test_inactive_hidden_unless_all(self):
        tid = self._save_tutor().json()["id"]
        self._save_tutor(id=tid, active=False)
        self.assertEqual(len(self.client.get("/internal/console/tutors", **self.H).json()["tutors"]), 0)
        self.assertEqual(len(self.client.get("/internal/console/tutors?all=1", **self.H).json()["tutors"]), 1)


class MoodleAutoEnrolTests(TestCase):
    def test_noop_when_disabled(self):
        from students import moodle
        with override_settings(MOODLE_WS_TOKEN=""):
            self.assertFalse(moodle.enabled())
            self.assertFalse(moodle.enrol("a@x.test", "online-safety"))

    def test_flatten(self):
        from students.moodle import _flatten
        out = _flatten({"enrolments": [{"userid": 1, "courseid": 2}]})
        self.assertEqual(out["enrolments[0][userid]"], 1)

    def test_enrol_resolves_and_posts(self):
        from unittest import mock
        from students import moodle
        calls = []

        def fake_ws(fn, params, timeout=10):
            calls.append(fn)
            if fn == "core_user_get_users_by_field":
                return [{"id": 11}]
            if fn == "core_course_get_courses_by_field":
                return {"courses": [{"id": 22}]}
            return None

        with override_settings(MOODLE_WS_TOKEN="t", MOODLE_WS_URL="https://m"):
            with mock.patch("students.moodle._ws", side_effect=fake_ws):
                ok = moodle.enrol("a@x.test", "online-safety")
        self.assertTrue(ok)
        self.assertIn("enrol_manual_enrol_users", calls)

    def test_enrol_swallows_errors(self):
        from unittest import mock
        from students import moodle
        with override_settings(MOODLE_WS_TOKEN="t", MOODLE_WS_URL="https://m"):
            with mock.patch("students.moodle._ws", side_effect=RuntimeError("boom")):
                self.assertFalse(moodle.enrol("a@x.test", "online-safety"))

    def test_signal_fires_on_enrolment_create(self):
        from unittest import mock
        u, s = make_user()
        with override_settings(MOODLE_AUTOENROL=True, MOODLE_WS_TOKEN="t", MOODLE_WS_URL="https://m"):
            with mock.patch("students.moodle.enrol", return_value=True) as m:
                with self.captureOnCommitCallbacks(execute=True):
                    Enrolment.objects.create(student=s, course_id="online-safety")
        m.assert_called_once_with(u.email, "online-safety")

    def test_signal_silent_when_disabled(self):
        from unittest import mock
        u, s = make_user()
        with override_settings(MOODLE_AUTOENROL=False):
            with mock.patch("students.moodle.enrol") as m:
                with self.captureOnCommitCallbacks(execute=True):
                    Enrolment.objects.create(student=s, course_id="online-safety")
        m.assert_not_called()


@override_settings(FILE_KEY=KEY)
class ConsoleAnalyticsTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def test_key_required(self):
        self.assertEqual(self.client.get("/internal/console/analytics").status_code, 404)

    def test_aggregates(self):
        from django.utils import timezone
        ua, sa = make_user("a@example.test")
        ub, sb = make_user("b@example.test")
        Enrolment.objects.create(student=sa, course_id="online-safety", completed_at=timezone.now())
        Enrolment.objects.create(student=sb, course_id="online-safety")
        Enrolment.objects.create(student=sa, course_id="ai-for-everyone")
        r = self.client.get("/internal/console/analytics", **self.H)
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["totals"]["learners"], 2)
        self.assertEqual(d["totals"]["enrolments"], 3)
        self.assertEqual(d["totals"]["completions"], 1)
        os_row = next(c for c in d["by_course"] if c["course"] == "online-safety")
        self.assertEqual(os_row["enrolled"], 2)
        self.assertEqual(os_row["complete"], 1)
        self.assertTrue(any(s["n"] >= 1 for s in d["signups"]))


@override_settings(FILE_KEY=KEY)
class HandedInWorkTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}
    TASK = "online-safety-w01-accounts-m1-how-passwords-are-stolen-task"

    def _post(self, path, **body):
        return self.client.post("/internal/" + path, json.dumps(body), content_type="application/json", **self.H)

    def _hand_in(self, **over):
        body = {"email": "ama@example.test", "course": "online-safety", "task": self.TASK, "title": "Task: Passwords", "submission": 41, "attempt": 1,
                "at": 1767000000, "text": "I <b>changed</b> all my passwords.", "files": [{"id": 7, "name": "notes.pdf", "size": 1200}], "result": "", "feedback": ""}
        return self._post("work", **{**body, **over})

    def _row(self, **q):
        return self.client.get("/internal/console/submissions", q, **self.H).json()

    def test_only_with_the_key(self):
        for p in ("console/submissions", "console/submission?id=1", "console/submission/file?id=1&file=1"):
            self.assertEqual(self.client.get("/internal/" + p).status_code, 404)
        self.assertEqual(self.client.post("/internal/work", "{}", content_type="application/json").status_code, 404)

    def test_hand_in_mark_and_hand_in_again(self):
        from unittest import mock

        from django.core import mail
        u, s = make_user("ama@example.test")
        Enrolment.objects.create(student=s, course_id="online-safety")
        self.assertEqual(self._hand_in().json()["status"], "submitted")
        self._hand_in(text="A better write-up")  # changed before marking: still one row
        self.assertEqual(self._row(status="submitted")["total"], 1)
        sid = self._row()["submissions"][0]["id"]
        d = self.client.get(f"/internal/console/submission?id={sid}", **self.H).json()
        self.assertEqual((d["text"], d["files"][0]["name"]), ("A better write-up", "notes.pdf"))
        self.assertEqual(self._post("console/submission/grade", id=sid, result="revise", notes="").status_code, 400)
        with mock.patch("students.moodle.grade_work") as g:
            self.assertEqual(self._post("console/submission/grade", id=sid, result="revise", notes="Add a <i>screenshot</i>", by="t@x.test").status_code, 200)
            self.assertEqual(self._post("console/submission/grade", id=sid, result="passed", by="other@x.test").status_code, 409)
        g.assert_called_once_with(41, "revise", "Add a <i>screenshot</i>")
        self._hand_in(result="revise", feedback="Add a <i>screenshot</i>")  # Moodle reports the same mark back: nothing changes
        call_command("send_outbox")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("screenshot", mail.outbox[0].body)
        self._hand_in(submission=42, attempt=2)
        self.assertEqual(self._row(status="submitted")["submissions"][0]["attempt"], 2)
        self.client.force_login(u)
        r = self.client.get("/courses/online-safety/")
        self.assertContains(r, "More work needed")
        self.assertContains(r, "Waiting for a tutor")
        self.assertNotContains(r, "<i>screenshot")
        self.assertIn("handed_in_work", self.client.get("/me/data/").json())

    def test_when_moodle_refuses_nothing_is_marked(self):
        from unittest import mock

        from students.moodle import WorkRefused
        from students.models import OutboxEmail, TaskSubmission
        make_user("ama@example.test")
        sid = self._hand_in().json()["id"]
        with mock.patch("students.moodle.grade_work", side_effect=WorkRefused("The learner has started a newer attempt.")):
            r = self._post("console/submission/grade", id=sid, result="passed")
        self.assertEqual((r.status_code, "newer attempt" in r.json()["error"]), (409, True))
        self.assertEqual(TaskSubmission.objects.get(pk=sid).status, "submitted")
        self.assertFalse(OutboxEmail.objects.exists())

    def test_marked_in_moodle_reaches_the_portal(self):
        make_user("ama@example.test")
        self._hand_in()
        self.assertEqual(self._hand_in(result="passed", feedback="Good").json()["status"], "passed")
        self.assertEqual(self._row(status="submitted")["total"], 0)

    def test_file_comes_from_moodle_and_only_if_it_belongs_to_the_work(self):
        from unittest import mock
        make_user("ama@example.test")
        sid = self._hand_in().json()["id"]
        with mock.patch("students.moodle.work_file", return_value=b"%PDF") as f:
            self.assertEqual(self.client.get(f"/internal/console/submission/file?id={sid}&file=7", **self.H).content, b"%PDF")
            self.assertEqual(self.client.get(f"/internal/console/submission/file?id={sid}&file=8", **self.H).status_code, 404)
        self.assertEqual(f.call_count, 1)

    def test_bad_reports_never_break(self):
        make_user("ama@example.test")
        self.assertEqual(self._hand_in(email="nobody@x.test").json(), {"ok": True, "known": False})
        for bad in ({"submission": "x"}, {"task": ""}):
            self.assertEqual(self._hand_in(**bad).status_code, 400)
        for odd in ({"at": "soon"}, {"at": 10 ** 20}, {"files": "x"}, {"files": [1, {"id": None}]}, {"attempt": -5}, {"text": None}):
            self.assertEqual(self._hand_in(**odd).status_code, 200, odd)

    def test_course_filter(self):
        make_user("ama@example.test")
        self._hand_in()
        self._hand_in(submission=50, course="networking")
        self.assertEqual(self._row(courses="networking")["total"], 1)
        self.assertEqual(self._row(courses="networking,online-safety")["total"], 2)

    @override_settings(MOODLE_INTERNAL_URL="", INTERNAL_KEY="test-internal")
    def test_not_linked_says_so(self):
        make_user("ama@example.test")
        sid = self._hand_in().json()["id"]
        self.assertIn("not linked", self._post("console/submission/grade", id=sid, result="passed").json()["error"])


@override_settings(FILE_KEY=KEY)
class InternalRobustnessTests(TestCase):
    H = {"HTTP_X_LIL_KEY": "test-internal"}

    def test_bad_limit_offset_dont_500(self):
        make_user("a@example.test")
        for qs in ("?limit=abc", "?offset=xyz", "?limit=-5", "?limit=9999", "?offset=-1"):
            r = self.client.get("/internal/console/learners" + qs, **self.H)
            self.assertEqual(r.status_code, 200, qs)
        # clamp upper bound
        self.assertLessEqual(self.client.get("/internal/console/learners?limit=9999", **self.H).json()["limit"], 200)
        self.assertGreaterEqual(self.client.get("/internal/console/learners?limit=0", **self.H).json()["limit"], 1)

    def test_malformed_json_body_is_400_not_500(self):
        # event/save validates fields; malformed body -> treated as empty -> 400 (title/starts_at required)
        r = self.client.post("/internal/console/event/save", "{not json",
                             content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 400)

    def test_empty_body_is_400_not_500(self):
        r = self.client.post("/internal/console/announcement/save", "",
                             content_type="application/json", **self.H)
        self.assertEqual(r.status_code, 400)


class PageHealthTests(TestCase):
    def test_every_link_a_learner_sees_opens(self):
        import re
        u, s = make_user()
        self.client.force_login(u, backend="students.auth.LilOIDCBackend")
        todo, seen = ["/dashboard/"], set()
        skip = re.compile(r"^/(static|login|logout|oidc|admin|go)/|/start/$|/leave/$")
        while todo:
            url = todo.pop()
            if url in seen or skip.search(url):
                continue
            seen.add(url)
            r = self.client.get(url)
            self.assertIn(r.status_code, (200, 302), url)
            if r.status_code == 200 and "html" in r.get("Content-Type", ""):
                todo += re.findall(r'href="(/[^"#?]*)"', r.content.decode())
        self.assertGreater(len(seen), 50)

    def test_no_inline_code_or_styles_in_templates(self):
        import re
        from pathlib import Path
        for f in Path(settings.BASE_DIR, "students", "templates").glob("**/*.html"):
            self.assertIsNone(re.search(r"\son[a-z]+=|\sstyle=|<style|<script(?![^>]*\ssrc=)", f.read_text()), f.name)

    def test_error_pages(self):
        self.assertContains(self.client.get("/no-such-page/"), "Page not found", status_code=404)
        from django.test import Client
        self.assertContains(Client(enforce_csrf_checks=True).post("/logout/"), "Please send that again", status_code=403)
        from django.template.loader import render_to_string
        self.assertIn("Something went wrong on our side", render_to_string("500.html"))


@override_settings(FILE_KEY=KEY)
class ConsoleWriteSafetyTests(TestCase):
    """The Console must never lose data, reach the wrong people, or get a server error for a bad value."""

    H = {"HTTP_X_LIL_KEY": "test-internal"}
    EVENT = {"title": "Clinic", "kind": "clinic", "scope": "all", "starts_at": "2099-03-01T10:00", "duration_minutes": "45"}

    def _post(self, path, **body):
        return self.client.post("/internal/console/" + path, json.dumps(body), content_type="application/json", **self.H)

    def test_bad_values_are_refused_with_a_reason(self):
        for bad in ({"duration_minutes": ""}, {"duration_minutes": "x"}, {"duration_minutes": 90000}, {"starts_at": "2099-13-45T10:00"},
                    {"title": "x" * 161}, {"kind": "party"}, {"scope": "planet"}, {"scope": "course", "scope_id": "no-such-course"},
                    {"scope": "cohort", "scope_id": "abc"}, {"join_url": "javascript:alert(1)"}, {"join_url": "http://x.test/a"},
                    {"title": None}, {"id": "abc"}):
            r = self._post("event/save", **{**self.EVENT, **bad})
            self.assertIn(r.status_code, (400, 404), bad)
            self.assertTrue(r.json()["error"], bad)
        for path in ("event/cancel", "event/broadcast", "announcement/broadcast", "tutor/unassign"):
            self.assertEqual(self._post(path, id="abc").status_code, 404, path)
        self.assertEqual(self._post("tutor/save", name="T", email="not-an-email").status_code, 400)

    def test_the_list_returns_all_that_the_edit_form_needs(self):
        self._post("event/save", **self.EVENT, summary="Bring questions", host_name="Isatu", recording_url="https://v.test/1")
        e = self.client.get("/internal/console/events", **self.H).json()["events"][0]
        self.assertEqual((e["summary"], e["host_name"], e["duration_minutes"], e["recording_url"]), ("Bring questions", "Isatu", 45, "https://v.test/1"))
        self.assertTrue(e["join_url"])

    def test_saving_a_tutor_keeps_what_was_not_sent(self):
        from students.models import Tutor
        tid = self._post("tutor/save", name="Tom", email="tom@x.test", bio="Ten years in networks").json()["id"]
        self._post("tutor/save", id=tid, name="Tom B", email="tom@x.test")
        t = Tutor.objects.get(pk=tid)
        self.assertEqual((t.name, t.bio), ("Tom B", "Ten years in networks"))
        self.assertEqual(self._post("tutor/save", id=tid, name="Tom", email="other@x.test").status_code, 409)

    def test_a_learner_who_becomes_a_tutor_keeps_one_account(self):
        from django.contrib.auth import get_user_model
        u, _ = make_user("ama@example.test")
        self._post("tutor/save", name="Ama", email="Ama@example.test")
        self.assertEqual(get_user_model().objects.filter(email__iexact="ama@example.test").count(), 1)

    def test_assignment_needs_a_real_course(self):
        tid = self._post("tutor/save", name="Tom", email="tom@x.test").json()["id"]
        r = self._post("tutor/assign", tutor_id=tid, scope="course", scope_id="no-such-course")
        self.assertEqual(r.status_code, 400)
        self.assertIn("no-such-course", r.json()["error"])
        self.assertEqual(self._post("tutor/assign", tutor_id=tid, scope="course", scope_id="online-safety", guide_kind="live").status_code, 400)
        self.assertEqual(self._post("tutor/assign", tutor_id=tid, scope="course", scope_id="online-safety").status_code, 200)

    def test_nobody_gets_an_invitation_twice_in_a_day(self):
        make_user("ama@example.test")
        eid = self._post("event/save", **self.EVENT).json()["id"]
        self.assertEqual(self._post("event/broadcast", id=eid).json()["queued"], 1)
        self.assertEqual(self._post("event/broadcast", id=eid).json()["queued"], 0)

    def test_announcement_to_nobody_stays_a_draft(self):
        aid = self._post("announcement/save", title="T", body="B").json()["id"]
        self.assertEqual(self._post("announcement/broadcast", id=aid).status_code, 409)
        self.assertEqual(self.client.get("/internal/console/announcements", **self.H).json()["announcements"][0]["status"], "draft")

    def test_foundations_reaches_everyone_and_leavers_get_nothing(self):
        make_user("ama@example.test")
        _, gone = make_user("gone@example.test")
        gone.deletion_requested_at = timezone.now()
        gone.save()
        aid = self._post("announcement/save", title="T", body="B", scope="path", scope_id="foundations").json()["id"]
        self.assertEqual(self._post("announcement/broadcast", id=aid).json()["recipients"], 1)

    def test_sent_announcement_is_on_the_dashboard_as_text(self):
        u, _ = make_user("ama@example.test")
        aid = self._post("announcement/save", title="Term dates", body="<script>x</script> See https://legasinstitute.com").json()["id"]
        self.client.force_login(u)
        self.assertNotContains(self.client.get("/dashboard/"), "Term dates")
        self._post("announcement/broadcast", id=aid)
        r = self.client.get("/dashboard/")
        self.assertContains(r, "Term dates")
        self.assertNotContains(r, "<script>x")


class OutboxTests(TestCase):
    def test_limits_failures_and_progress(self):
        from unittest import mock

        from django.core import mail
        from students import outbox
        from students.models import OutboxEmail
        self.assertEqual(outbox.queue("a:1", "Hi\nthere", "Body", [f"p{i}@x.test" for i in range(30)] + ["P1@x.test", ""]), 30)
        with override_settings(MAIL_PER_RUN=20, MAIL_DAILY_LIMIT=25):
            self.assertEqual(outbox.send()["sent"], 20)
            self.assertEqual(outbox.send()["sent"], 5)   # the daily limit
            self.assertEqual(outbox.send()["sent"], 0)
        self.assertEqual(outbox.progress("a:1"), {"waiting": 5, "failed": 0})
        self.assertEqual(len({m.to[0] for m in mail.outbox}), 25)
        with mock.patch("django.core.mail.backends.locmem.EmailBackend.open", side_effect=OSError("down")):
            outbox.send()  # a mail server that is down costs no attempt
        self.assertFalse(OutboxEmail.objects.filter(sent_at__isnull=True, attempts__gt=0).exists())
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("refused")):
            for _ in range(12):
                outbox.send()
        self.assertEqual(outbox.progress("a:1"), {"waiting": 0, "failed": 5})
        self.assertIn("refused", OutboxEmail.objects.filter(sent_at__isnull=True).first().error)
