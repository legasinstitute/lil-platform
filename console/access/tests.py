from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from access import audit, catalogue, changes, perms
from access.adapters.base import Adapter, AdapterError
from access.models import AuditEntry, ChangeRecord, Grant, Person, Role


def make_person(email="p@legasinstitute.com", name="Pat Person", owner=False, login=True):
    U = get_user_model()
    u = U.objects.create_user(username="sub-" + email, email=email)
    p = Person.objects.create(user=u, email=email, name=name, is_owner=owner)
    return u, p


class CatalogueTests(TestCase):
    def test_every_key_unique_and_wellformed(self):
        self.assertEqual(len(catalogue.ALL_KEYS), len(set(catalogue.ALL_KEYS)))
        for k in catalogue.ALL_KEYS:
            self.assertIn(".", k)
            self.assertTrue(catalogue.exists(k))

    def test_role_templates_reference_real_permissions(self):
        for role, keys in catalogue.ROLE_TEMPLATES.items():
            for k in keys:
                self.assertTrue(catalogue.exists(k), f"{role} references unknown {k}")


class PermTests(TestCase):
    def test_owner_holds_everything(self):
        _, owner = make_person(owner=True)
        for k in catalogue.ALL_KEYS:
            self.assertTrue(perms.has_perm(owner, k))

    def test_plain_person_holds_nothing(self):
        _, p = make_person()
        self.assertFalse(perms.has_perm(p, "people.view"))

    def test_grant_gives_exactly_one_permission(self):
        _, p = make_person()
        Grant.objects.create(person=p, permission="learners.view")
        self.assertTrue(perms.has_perm(p, "learners.view"))
        self.assertFalse(perms.has_perm(p, "learners.edit"))

    def test_scoped_grant(self):
        _, p = make_person()
        Grant.objects.create(person=p, permission="tutors.manage", scope_type="course", scope_id="online-safety")
        self.assertTrue(perms.has_perm(p, "tutors.manage", "course", "online-safety"))
        self.assertFalse(perms.has_perm(p, "tutors.manage", "course", "data-analysis"))
        # unscoped check passes (they clearly have the area)
        self.assertTrue(perms.has_perm(p, "tutors.manage"))

    def test_expired_grant_ignored(self):
        _, p = make_person()
        Grant.objects.create(person=p, permission="learners.view",
                             expires_at=timezone.now() - timedelta(days=1))
        self.assertFalse(perms.has_perm(p, "learners.view"))

    def test_suspended_person_holds_nothing(self):
        _, owner = make_person(owner=True)
        owner.suspended_at = timezone.now(); owner.save()
        self.assertFalse(perms.has_perm(owner, "people.view"))


class AuditChainTests(TestCase):
    def test_chain_links_and_verifies(self):
        audit.record("a@x.com", "people.view", "list")
        audit.record("a@x.com", "people.invite", "b@x.com")
        audit.record("a@x.com", "people.grant", "b@x.com:learners.view")
        ok, bad = audit.verify_chain()
        self.assertTrue(ok)
        self.assertIsNone(bad)
        entries = list(AuditEntry.objects.order_by("seq"))
        self.assertEqual(entries[0].prev_hash, "")
        self.assertEqual(entries[1].prev_hash, entries[0].entry_hash)

    def test_tampering_breaks_the_chain(self):
        audit.record("a@x.com", "people.view", "list")
        e2 = audit.record("a@x.com", "people.invite", "b@x.com")
        # tamper with an entry's content without recomputing the hash
        AuditEntry.objects.filter(pk=e2.pk).update(target="c@x.com")
        ok, bad = audit.verify_chain()
        self.assertFalse(ok)
        self.assertEqual(bad, e2.seq)


class ChangePipelineTests(TestCase):
    def test_dry_run_apply_succeeds_and_audits(self):
        cr = changes.apply_change("a@x.com", "people", "invite", "authentik",
                                  target="new@x.com", after={"email": "new@x.com", "name": "New"})
        self.assertEqual(cr.status, "applied")
        self.assertTrue(AuditEntry.objects.filter(action="people.invite").exists())

    def test_failure_retries_once_then_queues(self):
        # Monkeypatch the adapter to always fail.
        class Boom(Adapter):
            system = "authentik"
            def apply(self, change):
                raise AdapterError("nope")
        orig = changes.adapter_for
        changes.adapter_for = lambda system: Boom()
        try:
            cr = changes.apply_change("a@x.com", "people", "invite", "authentik", target="x")
        finally:
            changes.adapter_for = orig
        self.assertEqual(cr.status, "failed")
        self.assertEqual(cr.attempts, 2)
        self.assertIn("nope", cr.error)
        self.assertTrue(cr.unresolved)

    def test_scheduled_change_is_queued_not_applied(self):
        cr = changes.apply_change("a@x.com", "events", "broadcast", "console",
                                  scheduled_for=timezone.now() + timedelta(hours=2))
        self.assertEqual(cr.status, "scheduled")
        done = changes.run_due_scheduled(now=timezone.now() + timedelta(hours=3))
        self.assertEqual(len(done), 1)
        cr.refresh_from_db()
        self.assertEqual(cr.status, "applied")


class ViewAccessTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login(self, u):
        self.client.force_login(u)

    def test_dashboard_requires_person(self):
        self.assertEqual(self.client.get("/").status_code, 302)  # -> login

    def test_people_page_hidden_without_permission(self):
        u, p = make_person()
        self._login(u)
        self.assertEqual(self.client.get("/people/").status_code, 404)

    def test_people_page_shown_with_permission(self):
        u, p = make_person(owner=True)
        self._login(u)
        r = self.client.get("/people/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "People")

    def test_high_risk_action_requires_recent_auth(self):
        u, p = make_person(owner=True)
        self._login(u)
        # make the session's auth stale (older than the re-auth window)
        from django.utils import timezone
        sess = self.client.session
        sess["oidc_login_at"] = timezone.now().timestamp() - 10_000
        sess.save()
        r = self.client.post("/people/invite/", {"name": "New", "email": "new@x.com"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/reauth", r["Location"])

    def test_invite_after_reauth_creates_person_and_change(self):
        u, p = make_person(owner=True)
        self._login(u)
        self.client.post("/reauth/")  # stamp recent auth
        r = self.client.post("/people/invite/", {"name": "New Person", "email": "new@x.com"}, follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(Person.objects.filter(email="new@x.com").exists())
        self.assertTrue(ChangeRecord.objects.filter(action="invite", target="new@x.com").exists())

    def test_last_owner_cannot_be_removed(self):
        u, p = make_person(owner=True)
        Person.objects.filter(is_owner=True).exclude(pk=p.pk).update(is_owner=False)
        self._login(u)
        self.client.post("/reauth/")
        r = self.client.post(f"/people/{p.pk}/owner/", follow=True)
        p.refresh_from_db()
        self.assertTrue(p.is_owner)
        self.assertContains(r, "last Owner")

    def test_only_owner_can_grant_owner_permission(self):
        # a non-owner with people.grant cannot add the grant_owner permission
        uo, owner = make_person("o@x.com", owner=True)
        ua, admin = make_person("a@x.com")
        Grant.objects.create(person=admin, permission="people.grant")
        self._login(ua)
        self.client.post("/reauth/")
        self.client.post(f"/people/{owner.pk}/grant/",
                         {"permission": "people.grant_owner", "scope_type": "", "scope_id": ""})
        self.assertFalse(Grant.objects.filter(person=owner, permission="people.grant_owner").exists())

    def test_grant_and_remove_roundtrip(self):
        uo, owner = make_person("o@x.com", owner=True)
        ut, target = make_person("t@x.com")
        self._login(uo)
        self.client.post("/reauth/")
        self.client.post(f"/people/{target.pk}/grant/",
                         {"permission": "learners.view", "scope_type": "", "scope_id": ""})
        g = Grant.objects.get(person=target, permission="learners.view")
        self.assertTrue(perms.has_perm(target, "learners.view"))
        self.client.post(f"/people/{target.pk}/grant/{g.pk}/remove/")
        self.assertFalse(Grant.objects.filter(pk=g.pk).exists())

    def test_apply_role_copies_grants(self):
        uo, owner = make_person("o@x.com", owner=True)
        ut, target = make_person("t@x.com")
        tutor = Role.objects.get(name="Tutor")
        self._login(uo)
        self.client.post("/reauth/")
        self.client.post(f"/people/{target.pk}/role/", {"role": tutor.pk})
        self.assertTrue(perms.has_perm(target, "learners.view"))
        self.assertTrue(perms.has_perm(target, "events.view"))

    def test_audit_view_shows_chain_status(self):
        u, p = make_person(owner=True)
        self._login(u)
        r = self.client.get("/audit/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Chain verified")

    def test_healthz(self):
        self.assertEqual(self.client.get("/healthz").content, b"ok")


class SeedTests(TestCase):
    def test_seed_roles_is_idempotent_and_sets_owners(self):
        from django.core.management import call_command
        call_command("seed_roles")
        call_command("seed_roles")
        self.assertEqual(Role.objects.filter(name="Tutor").count(), 1)
        owners = list(Person.objects.filter(is_owner=True))
        self.assertEqual([p.email for p in owners], ["legasinstitute@gmail.com"])

    def test_seed_removes_pristine_legacy_owners_but_keeps_used_ones(self):
        from django.core.management import call_command
        from access.models import Grant
        # a legacy account that has been used (has a grant) must survive
        u, p = make_person("alfred@legasinstitute.com", owner=True)
        Grant.objects.create(person=p, permission="learners.view")
        # a pristine legacy account is removed
        Person.objects.create(email="fredo@legasinstitute.com", name="Fredo", is_owner=True)
        call_command("seed_roles")
        self.assertTrue(Person.objects.filter(email="alfred@legasinstitute.com").exists())
        self.assertFalse(Person.objects.filter(email="fredo@legasinstitute.com").exists())


from django.test import override_settings as _override


class CloudflareGateTests(TestCase):
    @_override(REQUIRE_CF_ACCESS=True, CF_ACCESS_VERIFY_JWT=False)
    def test_healthz_is_exempt_from_the_cf_gate(self):
        r = self.client.get("/healthz")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.content, b"ok")

    @_override(REQUIRE_CF_ACCESS=True, CF_ACCESS_VERIFY_JWT=False)
    def test_no_cf_identity_is_denied(self):
        r = self.client.get("/", HTTP_HOST="console.legasinstitute.com")
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "did not authenticate", status_code=403)

    @_override(REQUIRE_CF_ACCESS=True, CF_ACCESS_VERIFY_JWT=False)
    def test_authenticated_email_without_a_person_is_denied(self):
        r = self.client.get("/", HTTP_HOST="console.legasinstitute.com",
                             HTTP_CF_ACCESS_AUTHENTICATED_USER_EMAIL="stranger@example.com")
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "not a Console user", status_code=403)

    @_override(REQUIRE_CF_ACCESS=True, CF_ACCESS_VERIFY_JWT=False)
    def test_cf_access_logs_the_matching_person_straight_in(self):
        # No prior Django login: the gate authenticates from the Cloudflare identity alone.
        u, p = make_person(email="owner@legasinstitute.com", owner=True)
        p.user = None; p.save()
        r = self.client.get("/", HTTP_HOST="console.legasinstitute.com",
                             HTTP_CF_ACCESS_AUTHENTICATED_USER_EMAIL="owner@legasinstitute.com")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Welcome")


_CAT = __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "..", "content", "paths.yaml")


@_override(CATALOGUE_PATH=_CAT)
class AcademicsTests(TestCase):
    def setUp(self):
        from access import academics
        academics._data.cache_clear()

    def test_academics_hidden_without_permission(self):
        u, p = make_person()
        self.client.force_login(u)
        self.assertEqual(self.client.get("/academics/").status_code, 404)

    def test_academics_lists_paths_for_permitted_viewer(self):
        u, p = make_person()
        Grant.objects.create(person=p, permission="academics.view")
        self.client.force_login(u)
        r = self.client.get("/academics/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Digital Foundations")
        self.assertContains(r, "Paths &amp; courses")

    def test_path_detail(self):
        u, p = make_person(owner=True)
        self.client.force_login(u)
        r = self.client.get("/academics/foundations/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "digital-essentials")

    def test_unknown_path_404(self):
        u, p = make_person(owner=True)
        self.client.force_login(u)
        self.assertEqual(self.client.get("/academics/nope/").status_code, 404)

    def test_counts(self):
        from access import academics
        academics._data.cache_clear()
        c = academics.counts()
        self.assertGreaterEqual(c["paths"], 20)
        self.assertGreaterEqual(c["open"], 1)


class CloudflareSyncTests(TestCase):
    def test_invite_syncs_to_cloudflare_access(self):
        from access.models import ChangeRecord
        u, p = make_person("boss@legasinstitute.com", owner=True)
        self.client.force_login(u)
        self.client.post("/reauth/")
        self.client.post("/people/invite/", {"name": "New Staff", "email": "staff@legasinstitute.com"})
        cr = ChangeRecord.objects.filter(target_system="cloudflare", action="access_add",
                                         target="staff@legasinstitute.com").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.status, "applied")  # dry-run (no token) still confirms

    def test_suspend_removes_from_cloudflare_access(self):
        from access.models import ChangeRecord
        uo, owner = make_person("boss@legasinstitute.com", owner=True)
        ut, target = make_person("staff@legasinstitute.com")
        self.client.force_login(uo)
        self.client.post("/reauth/")
        self.client.post(f"/people/{target.pk}/suspend/")
        self.assertTrue(ChangeRecord.objects.filter(target_system="cloudflare", action="access_remove",
                                                    target="staff@legasinstitute.com").exists())

    def test_adapter_adds_and_removes_emails(self):
        from access.adapters.cloudflare import CloudflareAccessAdapter
        from access.models import ChangeRecord
        # fake the policy state and HTTP
        state = {"include": [{"email": {"email": "legasinstitute@gmail.com"}}], "name": "x", "precedence": 1}
        a = CloudflareAccessAdapter(dry_run=False, config={"token": "t", "account_id": "a",
                                                           "app_id": "ap", "policy_id": "po"})
        calls = []
        def fake_req(method, path, body=None):
            calls.append((method, body))
            return state
        a._req = fake_req
        cr = ChangeRecord(area="people", action="access_add", target_system="cloudflare",
                          after={"email": "staff@legasinstitute.com"})
        a._access_add(cr)
        # the PUT body should include both emails
        put = [c for c in calls if c[0] == "PUT"][-1]
        emails = {i["email"]["email"] for i in put[1]["include"]}
        self.assertEqual(emails, {"legasinstitute@gmail.com", "staff@legasinstitute.com"})


class LogoutTests(TestCase):
    @_override(REQUIRE_CF_ACCESS=True, CF_ACCESS_VERIFY_JWT=False)
    def test_logout_clears_session_and_goes_to_cloudflare_logout(self):
        u, p = make_person("legasinstitute@gmail.com", owner=True)
        r = self.client.get("/logout/", HTTP_HOST="console.legasinstitute.com",
                            HTTP_CF_ACCESS_AUTHENTICATED_USER_EMAIL="legasinstitute@gmail.com")
        self.assertEqual(r.status_code, 302)
        self.assertIn("cloudflareaccess.com/cdn-cgi/access/logout", r["Location"])
        # the Django session is gone
        self.assertNotIn("_auth_user_id", self.client.session)

    @_override(REQUIRE_CF_ACCESS=False)
    def test_logout_in_dev_goes_to_goodbye(self):
        u, p = make_person(owner=True)
        self.client.force_login(u)
        r = self.client.get("/logout/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/goodbye", r["Location"])


class PortalClientTests(TestCase):
    def test_unconfigured_raises(self):
        from access import portal_client
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            self.assertFalse(portal_client.configured())
            self.assertRaises(portal_client.PortalUnavailable, portal_client.overview)

    def test_call_sends_key_and_parses(self):
        from unittest import mock
        from access import portal_client

        class FakeResp:
            def __init__(self, body): self._b = body
            def read(self): return self._b
            def __enter__(self): return self
            def __exit__(self, *a): return False

        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            captured["key"] = req.headers.get("X-lil-key")
            return FakeResp(b'{"total": 3, "learners": []}')

        with self.settings(PORTAL_INTERNAL_URL="http://10.42.1.2:8000", PORTAL_INTERNAL_KEY="sekret"):
            with mock.patch("urllib.request.urlopen", fake_urlopen):
                out = portal_client.learners(q="ama", limit=50, offset=0)
        self.assertEqual(out["total"], 3)
        self.assertEqual(captured["key"], "sekret")
        self.assertIn("/internal/console/learners", captured["url"])
        self.assertIn("q=ama", captured["url"])


class LearnerViewTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login_with(self, perm):
        u, p = make_person()
        Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_learners_hidden_without_permission(self):
        u, p = make_person()
        self.client.force_login(u)
        self.assertEqual(self.client.get("/learners/").status_code, 404)

    def test_learners_offline_when_link_down(self):
        self._login_with("learners.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/learners/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not reachable")

    def test_learners_live_list(self):
        from unittest import mock
        self._login_with("learners.view")
        rows = {"total": 1, "learners": [{"student_number": "LIL-1", "name": "Ama K",
                "email": "ama@x.test", "onboarded": True, "courses_enrolled": 2,
                "courses_complete": 1, "cohort": "", "foundations_exempt": False}]}
        with mock.patch("access.portal_client.learners", return_value=rows):
            r = self.client.get("/learners/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "LIL-1")
        self.assertContains(r, "Ama K")

    def test_learner_detail_live(self):
        from unittest import mock
        self._login_with("learners.view")
        detail = {"found": True, "student_number": "LIL-1", "name": "Ama K", "full_name": "Ama Kamara",
                  "email": "ama@x.test", "courses_enrolled": 2, "courses_complete": 1,
                  "certificates": [], "enrolments": [{"title": "Online Safety", "percent": 50,
                  "complete": False}], "help_threads": 0, "foundations_exempt": False}
        with mock.patch("access.portal_client.learner", return_value=detail):
            r = self.client.get("/learners/LIL-1/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Online Safety")

    def test_learner_detail_404_when_not_found(self):
        from unittest import mock
        self._login_with("learners.view")
        with mock.patch("access.portal_client.learner", return_value={"found": False}):
            self.assertEqual(self.client.get("/learners/NOPE/").status_code, 404)

    def test_exempt_requires_permission(self):
        self._login_with("learners.view")  # view only, not exempt
        self.assertEqual(self.client.post("/learners/LIL-1/exempt/", {"exempt": "1"}).status_code, 404)

    def test_exempt_emits_change_and_applies_dry_run(self):
        self._login_with("learners.exempt")
        r = self.client.post("/learners/LIL-1/exempt/", {"exempt": "1"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(action="set_exempt", target="LIL-1").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.target_system, "portal")
        self.assertEqual(cr.after["exempt"], True)
        self.assertEqual(cr.status, "applied")  # dry-run in tests


class PortalAdapterTests(TestCase):
    def test_set_exempt_calls_client_when_live(self):
        from unittest import mock
        from access.adapters.portal import PortalAdapter

        cr = ChangeRecord.objects.create(actor_email="o@legasinstitute.com", area="learners",
            action="set_exempt", target_system="portal", target="LIL-1",
            after={"number": "LIL-1", "exempt": True, "by": "o@legasinstitute.com"})
        with mock.patch("access.portal_client.set_exempt", return_value={"ok": True, "foundations_exempt": True}) as m:
            out = PortalAdapter(dry_run=False)._set_exempt(cr)
        m.assert_called_once_with("LIL-1", True, "o@legasinstitute.com")
        self.assertTrue(out["ok"])


class RosterViewTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login_with(self, *perms_):
        u, p = make_person()
        for perm in perms_:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_each_roster_hidden_without_permission(self):
        u, p = make_person()
        self.client.force_login(u)
        for path in ("/tutors/", "/cohorts/", "/events/"):
            self.assertEqual(self.client.get(path).status_code, 404, path)

    def test_tutors_live(self):
        from unittest import mock
        self._login_with("tutors.view")
        payload = {"tutors": [{"name": "Mr Bah", "headline": "Networks", "contact": "bah@x.test", "covers": []}]}
        with mock.patch("access.portal_client.tutors", return_value=payload):
            r = self.client.get("/tutors/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Mr Bah")

    def test_cohorts_offline(self):
        from access import portal_client
        self._login_with("cohorts.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/cohorts/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not reachable")

    def test_events_live(self):
        from unittest import mock
        self._login_with("events.view")
        payload = {"events": [{"title": "Kickoff", "kind": "live", "scope": "cohort", "scope_id": "1",
                   "starts_at": "2026-02-01T10:00:00+00:00", "cancelled": False, "has_recording": False}]}
        with mock.patch("access.portal_client.events", return_value=payload):
            r = self.client.get("/events/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Kickoff")

    def test_dashboard_shows_live_overview(self):
        from unittest import mock
        self._login_with("learners.view")
        ov = {"learners": 12, "onboarded": 9, "enrolments": 30, "completions": 7,
              "certificates": 4, "cohorts": 2, "tutors": 3, "events_upcoming": 1, "help_open": 0}
        with mock.patch("access.portal_client.overview", return_value=ov):
            r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "12")  # learner count

    def test_dashboard_overview_offline_is_graceful(self):
        self._login_with("learners.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "offline")


class MoodleAdapterTests(TestCase):
    def _change(self, action, after):
        return ChangeRecord.objects.create(actor_email="o@legasinstitute.com", area="moodle",
            action=action, target_system="moodle", target="x", after=after)

    def test_flatten_nested_params(self):
        from access.adapters.moodle import _flatten
        out = _flatten({"enrolments": [{"roleid": 5, "userid": 1, "courseid": 2}]})
        self.assertEqual(out["enrolments[0][roleid]"], 5)
        self.assertEqual(out["enrolments[0][userid]"], 1)
        self.assertEqual(out["enrolments[0][courseid]"], 2)

    def test_dry_run_does_not_call(self):
        from access.adapters.moodle import MoodleAdapter
        cr = self._change("enrol", {"email": "a@x.test", "course": "online-safety"})
        out = MoodleAdapter(dry_run=True, config={"url": "https://m", "token": "t"}).apply(cr)
        self.assertTrue(out["dry_run"])

    def test_enrol_resolves_and_calls(self):
        from unittest import mock
        from access.adapters.moodle import MoodleAdapter, STUDENT_ROLE_ID
        cr = self._change("enrol", {"email": "a@x.test", "course": "online-safety"})
        ad = MoodleAdapter(dry_run=False, config={"url": "https://m", "token": "t"})
        calls = []

        def fake_ws(fn, params):
            calls.append((fn, params))
            if fn == "core_user_get_users_by_field":
                return [{"id": 42}]
            if fn == "core_course_get_courses_by_field":
                return {"courses": [{"id": 7}]}
            return None  # enrol returns null on success

        with mock.patch.object(ad, "_ws", side_effect=fake_ws):
            out = ad._enrol(cr)
        self.assertEqual(out["userid"], 42)
        self.assertEqual(out["courseid"], 7)
        enrol_call = [c for c in calls if c[0] == "enrol_manual_enrol_users"][0]
        self.assertEqual(enrol_call[1]["enrolments"][0]["roleid"], STUDENT_ROLE_ID)

    def test_ws_raises_on_moodle_exception(self):
        from unittest import mock
        from access.adapters.base import AdapterError
        from access.adapters.moodle import MoodleAdapter
        ad = MoodleAdapter(dry_run=False, config={"url": "https://m", "token": "t"})

        class R:
            def read(self): return b'{"exception":"webservice_access_exception","errorcode":"accessexception","message":"no access"}'
            def __enter__(self): return self
            def __exit__(self, *a): return False

        with mock.patch("urllib.request.urlopen", return_value=R()):
            self.assertRaises(AdapterError, ad._ws, "enrol_manual_enrol_users", {})


class MoodleEnrolViewTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login_with(self, perm):
        u, p = make_person()
        Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_requires_moodle_enrol_permission(self):
        self._login_with("learners.view")
        self.assertEqual(self.client.post("/learners/LIL-1/moodle/",
                         {"course": "online-safety", "action": "enrol"}).status_code, 404)

    def test_enrol_emits_change(self):
        from unittest import mock
        self._login_with("moodle.enrol")
        with mock.patch("access.portal_client.learner",
                        return_value={"found": True, "email": "a@x.test", "student_number": "LIL-1"}):
            r = self.client.post("/learners/LIL-1/moodle/", {"course": "online-safety", "action": "enrol"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(target_system="moodle", action="enrol").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.after["email"], "a@x.test")
        self.assertEqual(cr.after["course"], "online-safety")
        self.assertEqual(cr.status, "applied")  # dry-run in tests


@_override(CATALOGUE_PATH=_CAT)
class ConsoleEventManageTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        from access import academics
        academics._data.cache_clear()
        call_command("seed_roles")

    def _login_with(self, *perms_):
        u, p = make_person()
        for perm in perms_:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_new_form_needs_events_manage(self):
        self._login_with("events.view")
        self.assertEqual(self.client.get("/events/new/").status_code, 404)

    def test_new_form_renders(self):
        self._login_with("events.manage")
        r = self.client.get("/events/new/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "New event")

    def test_save_emits_change(self):
        self._login_with("events.manage")
        r = self.client.post("/events/save/", {"title": "Kickoff", "kind": "class", "scope": "all",
                             "starts_at": "2026-03-01T10:00", "duration_minutes": "60"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(action="event_save", target_system="portal").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.after["title"], "Kickoff")
        self.assertEqual(cr.status, "applied")  # dry-run

    def test_save_rejects_missing_title(self):
        self._login_with("events.manage")
        self.client.post("/events/save/", {"title": "", "starts_at": "2026-03-01T10:00"})
        self.assertFalse(ChangeRecord.objects.filter(action="event_save").exists())

    def test_cancel_and_broadcast_perms(self):
        # events.manage can cancel; broadcast needs events.broadcast
        self._login_with("events.manage")
        self.assertEqual(self.client.post("/events/5/cancel/").status_code, 302)
        self.assertTrue(ChangeRecord.objects.filter(action="event_cancel", target="5").exists())
        self.assertEqual(self.client.post("/events/5/broadcast/").status_code, 404)  # no broadcast perm

    def test_broadcast_with_perm(self):
        self._login_with("events.broadcast")
        r = self.client.post("/events/9/broadcast/")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ChangeRecord.objects.filter(action="event_broadcast", target="9").exists())


class PortalEventAdapterTests(TestCase):
    def test_adapter_event_actions_call_client(self):
        from unittest import mock
        from access.adapters.portal import PortalAdapter
        ad = PortalAdapter(dry_run=False)
        cr = ChangeRecord.objects.create(actor_email="o@legasinstitute.com", area="events",
            action="event_save", target_system="portal", target="x", after={"title": "T", "by": "o@legasinstitute.com"})
        with mock.patch("access.portal_client.event_save", return_value={"ok": True, "id": 1}) as m:
            out = ad._event_save(cr)
        m.assert_called_once()
        self.assertTrue(out["ok"])


@_override(CATALOGUE_PATH=_CAT)
class ConsoleAnnouncementTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        from access import academics
        academics._data.cache_clear()
        call_command("seed_roles")

    def _login_with(self, *perms_):
        u, p = make_person()
        for perm in perms_:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_list_needs_view(self):
        u, p = make_person()
        self.client.force_login(u)
        self.assertEqual(self.client.get("/announcements/").status_code, 404)

    def test_list_offline_graceful(self):
        self._login_with("announcements.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/announcements/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not reachable")

    def test_draft_needs_draft_perm(self):
        self._login_with("announcements.view")
        self.assertEqual(self.client.get("/announcements/new/").status_code, 404)

    def test_save_emits_change(self):
        self._login_with("announcements.draft")
        r = self.client.post("/announcements/save/", {"title": "Welcome", "body": "Hi", "scope": "all"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(action="announcement_save", target_system="portal").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.after["title"], "Welcome")

    def test_save_rejects_empty(self):
        self._login_with("announcements.draft")
        self.client.post("/announcements/save/", {"title": "", "body": ""})
        self.assertFalse(ChangeRecord.objects.filter(action="announcement_save").exists())

    def test_broadcast_needs_broadcast_perm(self):
        self._login_with("announcements.draft")
        self.assertEqual(self.client.post("/announcements/3/broadcast/").status_code, 404)

    def test_broadcast_with_perm(self):
        self._login_with("announcements.broadcast")
        r = self.client.post("/announcements/3/broadcast/")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ChangeRecord.objects.filter(action="announcement_broadcast", target="3").exists())


@_override(CATALOGUE_PATH=_CAT)
class ConsoleTutorManageTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        from access import academics
        academics._data.cache_clear()
        call_command("seed_roles")

    def _login_with(self, *perms_):
        u, p = make_person()
        for perm in perms_:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_new_needs_manage(self):
        self._login_with("tutors.view")
        self.assertEqual(self.client.get("/tutors/new/").status_code, 404)

    def test_new_form_renders(self):
        self._login_with("tutors.manage")
        self.assertEqual(self.client.get("/tutors/new/").status_code, 200)

    def test_save_emits_change(self):
        self._login_with("tutors.manage")
        r = self.client.post("/tutors/save/", {"name": "Mr Bah", "email": "bah@x.test"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(action="tutor_save", target_system="portal").first()
        self.assertIsNotNone(cr)
        self.assertEqual(cr.after["email"], "bah@x.test")

    def test_save_rejects_missing(self):
        self._login_with("tutors.manage")
        self.client.post("/tutors/save/", {"name": "", "email": ""})
        self.assertFalse(ChangeRecord.objects.filter(action="tutor_save").exists())

    def test_assign_emits_change(self):
        self._login_with("tutors.manage")
        r = self.client.post("/tutors/assign/", {"tutor_id": "1", "scope": "course",
                             "scope_id": "online-safety", "guide_kind": "recorded", "guide_url": "https://y"})
        self.assertEqual(r.status_code, 302)
        cr = ChangeRecord.objects.filter(action="tutor_assign").first()
        self.assertEqual(cr.after["scope_id"], "online-safety")
        self.assertEqual(cr.after["guide_kind"], "recorded")

    def test_assign_needs_scope_id(self):
        self._login_with("tutors.manage")
        self.client.post("/tutors/assign/", {"tutor_id": "1", "scope": "course", "scope_id": ""})
        self.assertFalse(ChangeRecord.objects.filter(action="tutor_assign").exists())

    def test_unassign_emits_change(self):
        self._login_with("tutors.manage")
        self.client.post("/tutors/assignment/4/remove/")
        self.assertTrue(ChangeRecord.objects.filter(action="tutor_unassign", target="4").exists())


class ConsoleAnalyticsViewTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login_with(self, perm):
        u, p = make_person()
        Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_needs_analytics_view(self):
        u, p = make_person()
        self.client.force_login(u)
        self.assertEqual(self.client.get("/analytics/").status_code, 404)

    def test_offline_graceful(self):
        self._login_with("analytics.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/analytics/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not reachable")

    def test_renders_live_aggregates(self):
        from unittest import mock
        self._login_with("analytics.view")
        payload = {"totals": {"learners": 12, "onboarded": 9, "enrolments": 30, "completions": 7,
                   "certificates": 4},
                   "by_course": [{"course": "online-safety", "enrolled": 10, "complete": 4}],
                   "by_path": [{"path": "foundations", "learners": 9}],
                   "cohorts": [{"name": "Freetown Jan", "members": 5, "active": True}],
                   "signups": [{"month": "2026-11", "n": 6}]}
        with mock.patch("access.portal_client.analytics", return_value=payload):
            r = self.client.get("/analytics/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "online-safety")
        self.assertContains(r, "Freetown Jan")
        self.assertContains(r, "2026-11")


class ConsoleSettingsUITests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login(self, owner=False, perm=None):
        u, p = make_person(owner=owner)
        if perm:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_requires_settings_perm(self):
        self._login()
        self.assertEqual(self.client.get("/settings/").status_code, 404)

    def test_owner_can_view(self):
        self._login(owner=True)
        self.assertEqual(self.client.get("/settings/").status_code, 200)

    def test_add_and_update_setting(self):
        from access.models import ConsoleSetting
        self._login(perm="console.settings.edit")
        self.client.post("/settings/save/", {"key": "analytics_embed_url", "value": "https://x"})
        s = ConsoleSetting.objects.get(key="analytics_embed_url")
        self.assertEqual(s.value, "https://x")
        self.client.post("/settings/save/", {"key": "analytics_embed_url", "value": "https://y"})
        s.refresh_from_db()
        self.assertEqual(s.value, "https://y")
        self.assertTrue(AuditEntry.objects.filter(action="console.settings.save").exists())

    def test_blank_key_rejected(self):
        from access.models import ConsoleSetting
        self._login(perm="console.settings.edit")
        self.client.post("/settings/save/", {"key": "", "value": "x"})
        self.assertEqual(ConsoleSetting.objects.count(), 0)

    def test_delete_setting(self):
        from access.models import ConsoleSetting
        self._login(perm="console.settings.edit")
        ConsoleSetting.objects.create(key="flag", value="1")
        self.client.post("/settings/flag/delete/")
        self.assertFalse(ConsoleSetting.objects.filter(key="flag").exists())


class ConsoleGradingTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles")

    def _login_with(self, *perms_):
        u, p = make_person()
        for perm in perms_:
            Grant.objects.create(person=p, permission=perm)
        self.client.force_login(u)
        return u, p

    def test_queue_needs_learners_view(self):
        u, p = make_person()
        self.client.force_login(u)
        self.assertEqual(self.client.get("/grading/").status_code, 404)

    def test_queue_offline_graceful(self):
        self._login_with("learners.view")
        with self.settings(PORTAL_INTERNAL_URL="", PORTAL_INTERNAL_KEY=""):
            r = self.client.get("/grading/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not reachable")

    WORK = {"id": 5, "student": "Ama K", "student_number": "LIL-1", "course": "online-safety", "course_title": "Online Safety", "module": "m1",
            "title": "How passwords are stolen", "attempt": 1, "status": "submitted", "graded_by": "", "submitted_at": "2026-12-01T10:00:00+00:00",
            "graded_at": None, "text": "I did <script>x</script> it", "files": [{"id": 7, "name": "a.pdf", "size": 10}], "feedback": "", "others": [],
            "work": {"brief": "Find the weak ones", "deliverable": "A list", "questions": [{"ask": "Why?", "guidance": "Reuse"}], "rubric": ["All found"]}}

    def _work(self, **over):
        return mock.patch("access.portal_client.submission", return_value={**self.WORK, **over})

    def test_queue_lists_work(self):
        self._login_with("learners.view")
        with mock.patch("access.portal_client.submissions", return_value={"total": 1, "submissions": [{**self.WORK, "files": 1}]}) as m:
            r = self.client.get("/grading/?status=bogus&page=999999999999")
        self.assertContains(r, "Ama K")
        self.assertEqual((m.call_args.kwargs["status"], m.call_args.kwargs["courses"], m.call_args.kwargs["offset"]), ("submitted", "", 0))

    def test_detail_shows_the_work_and_the_rubric_safely(self):
        self._login_with("learners.view")
        with self._work():
            r = self.client.get("/grading/5/")
        for text in ("How passwords are stolen", "a.pdf", "Reuse", "All found", "&lt;script&gt;"):
            self.assertContains(r, text)
        self.assertNotContains(r, "<script>x")
        self.assertNotContains(r, "Your mark")  # may look, may not mark

    def test_a_tutor_for_one_course_sees_only_that_course(self):
        u, p = make_person()
        for perm in ("learners.view", "learners.edit"):
            Grant.objects.create(person=p, permission=perm, scope_type="course", scope_id="networking")
        self.client.force_login(u)
        with mock.patch("access.portal_client.submissions", return_value={"total": 0, "submissions": []}) as m:
            self.client.get("/grading/")
        self.assertEqual(m.call_args.kwargs["courses"], "networking")
        with self._work():
            for r in (self.client.get("/grading/5/"), self.client.get("/grading/5/files/7/"), self.client.post("/grading/5/mark/", {"result": "passed"})):
                self.assertEqual(r.status_code, 404)
        with mock.patch("access.portal_client.learner", return_value={"found": True, "enrolments": [{"course": "online-safety"}]}):
            self.assertEqual(self.client.get("/learners/LIL-1/").status_code, 404)
        self.assertFalse(ChangeRecord.objects.exists())

    def test_file_is_a_download_and_is_audited(self):
        self._login_with("learners.view")
        with self._work(), mock.patch("access.portal_client.submission_file", return_value=b"<html>"):
            r = self.client.get("/grading/5/files/7/")
            self.assertEqual(self.client.get("/grading/5/files/8/").status_code, 404)
        self.assertIn("attachment", r["Content-Disposition"])
        self.assertEqual((r["Content-Type"], b"".join(r.streaming_content)), ("application/octet-stream", b"<html>"))
        self.assertIn("sandbox", r["Content-Security-Policy"])
        self.assertTrue(AuditEntry.objects.filter(action="learners.work_file").exists())

    def test_grading_needs_learners_edit(self):
        self._login_with("learners.view")  # view only
        self.assertEqual(self.client.post("/grading/5/mark/", {"result": "passed"}).status_code, 404)

    def test_grade_emits_change(self):
        self._login_with("learners.edit")
        with self._work():
            r = self.client.post("/grading/5/mark/", {"result": "passed", "notes": "good"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ChangeRecord.objects.get(action="submission_grade", target="5").after["result"], "passed")

    def test_grade_validates_and_keeps_the_feedback(self):
        self._login_with("learners.view", "learners.edit")
        with self._work():
            self.assertContains(self.client.post("/grading/5/mark/", {"result": "bogus", "notes": "typed text"}), "typed text", status_code=400)
            self.assertContains(self.client.post("/grading/5/mark/", {"result": "revise"}), "what the learner should improve", status_code=400)
            self.assertFalse(ChangeRecord.objects.filter(action="submission_grade").exists())
            from access import portal_client
            with self.settings(**HonestChangeTests.LIVE), mock.patch("access.portal_client.submission_grade", side_effect=portal_client.PortalRefused("already marked by Tom")):
                r = self.client.post("/grading/5/mark/", {"result": "passed", "notes": "typed text"})
        self.assertContains(r, "already marked by Tom", status_code=409)
        self.assertContains(r, "typed text", status_code=409)

    def test_unknown_work_is_a_plain_404(self):
        from access import portal_client
        self._login_with("learners.view")
        with mock.patch("access.portal_client.submission", side_effect=portal_client.PortalRefused("not found")):
            self.assertEqual(self.client.get("/grading/99/").status_code, 404)

    def test_tutor_role_includes_learners_edit(self):
        from access.models import Role
        self.assertIn("learners.edit", Role.objects.get(name="Tutor").permissions)


class PageHealthTests(TestCase):
    """Every link a person is shown opens for that person, and nothing relies on code the security policy blocks."""

    def sign_in(self, email="v@x.com", **kw):
        u, p = make_person(email=email, **kw)
        self.client.force_login(u, backend="django.contrib.auth.backends.ModelBackend")
        return p

    def test_each_single_permission_shows_only_links_that_open(self):
        from access.context import NAV
        p = self.sign_in()
        for perm, url, label, _ in NAV:
            p.grants.all().delete()
            Grant.objects.create(person=p, permission=perm)
            html = self.client.get("/").content.decode()
            links = {h for h in __import__("re").findall(r'href="(/[^"#]*)"', html) if not h.startswith("/static/")}
            self.assertGreater(len(links), 1, perm)
            for h in links:
                self.assertEqual(self.client.get(h).status_code, 200, f"{perm} shows {h}")

    def test_no_permissions_says_so(self):
        self.sign_in()
        self.assertContains(self.client.get("/"), "you have no permissions yet")

    def test_no_inline_code_or_styles_in_templates(self):
        import re
        from pathlib import Path
        for f in Path(__file__).parent.glob("templates/**/*.html"):
            self.assertIsNone(re.search(r"\son[a-z]+=|\sstyle=|<style|<script(?![^>]*\ssrc=)", f.read_text()), f.name)

    def test_error_pages(self):
        r = self.client.get("/no-such-page/")
        self.assertContains(r, "Page not found", status_code=404)
        from django.test import Client
        self.assertContains(Client(enforce_csrf_checks=True).post("/logout/"), "Please send that again", status_code=403)
        from django.template.loader import render_to_string
        self.assertIn("Something went wrong on our side", render_to_string("500.html"))

    def test_audit_ip_cannot_be_written_by_the_visitor(self):
        self.sign_in(owner=True)
        self.client.get("/people/", HTTP_X_FORWARDED_FOR="6.6.6.6", HTTP_CF_CONNECTING_IP="192.0.2.7")
        self.assertEqual(AuditEntry.objects.order_by("-seq").first().ip, "192.0.2.7")


class HonestChangeTests(TestCase):
    """The Console says "done" only when the other system said so."""

    LIVE = {"ADAPTERS_DRY_RUN": False, "CF_API_TOKEN": "", "AUTHENTIK_API_URL": "", "AUTHENTIK_API_TOKEN": "",
            "MOODLE_WS_TOKEN": "", "PORTAL_INTERNAL_URL": "http://portal.test", "PORTAL_INTERNAL_KEY": "k"}

    def setUp(self):
        u, self.owner = make_person("o@x.com", owner=True)
        self.client.force_login(u)

    def test_live_without_a_key_fails_with_the_reason(self):
        with self.settings(**{**self.LIVE, "PORTAL_INTERNAL_KEY": ""}):
            for system, word in (("cloudflare", "CF_API_TOKEN"), ("authentik", "AUTHENTIK_API_TOKEN"),
                                 ("moodle", "MOODLE_WS_TOKEN"), ("portal", "PORTAL_INTERNAL_KEY")):
                cr = changes.apply_change("a@x.com", "t", "x", system)
                self.assertEqual((cr.status, cr.attempts), ("failed", 1), system)
                self.assertIn(word, cr.error)

    def test_an_unexpected_fault_is_recorded_not_shown_as_a_crash(self):
        with mock.patch("access.changes.adapter_for", return_value=mock.Mock(apply=mock.Mock(side_effect=ValueError("x")))):
            cr = changes.apply_change("a@x.com", "t", "x", "portal")
        self.assertEqual(cr.status, "failed")
        self.assertIn("ValueError", cr.error)

    def _portal(self, code, body):
        import io
        import urllib.error
        return mock.patch("urllib.request.urlopen", side_effect=urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(body)))

    def test_refusal_is_shown_once_and_the_form_keeps_what_was_typed(self):
        form = {"title": "Kickoff", "kind": "class", "scope": "course", "scope_id": "nope", "starts_at": "2099-03-01T10:00", "duration_minutes": "60"}
        with self.settings(**self.LIVE), self._portal(400, b'{"ok": false, "error": "There is no course with the id nope."}') as m:
            r = self.client.post("/events/save/", form)
        self.assertEqual(m.call_count, 1)
        self.assertContains(r, "There is no course with the id nope.", status_code=400)
        self.assertContains(r, 'value="Kickoff"', status_code=400)
        self.assertContains(r, 'value="2099-03-01T10:00"', status_code=400)

    def test_a_lost_answer_is_not_sent_twice(self):
        with self.settings(**self.LIVE), mock.patch("urllib.request.urlopen", side_effect=TimeoutError) as m:
            self.client.post("/announcements/3/broadcast/")
        self.assertEqual(m.call_count, 1)
        self.assertEqual(ChangeRecord.objects.get(action="announcement_broadcast").status, "failed")

    def test_invite_and_suspend_tell_the_truth(self):
        with self.settings(**self.LIVE):
            r = self.client.post("/people/invite/", {"name": "New", "email": "new@x.com"}, follow=True)
            self.assertContains(r, "cannot sign in yet")
            p = Person.objects.get(email="new@x.com")
            r = self.client.post(f"/people/{p.pk}/suspend/", follow=True)
            self.assertContains(r, "One step is left in the queue")
            p.refresh_from_db()
            self.assertFalse(p.active)
        self.assertFalse(ChangeRecord.objects.filter(target_system="authentik").exists())  # that link is not set up
        r = self.client.post("/people/invite/", {"name": "New", "email": "not an email"}, follow=True)
        self.assertContains(r, "valid email")

    def test_suspend_finds_the_sign_in_account_by_email(self):
        from access.adapters.authentik import AuthentikAdapter
        a, calls = AuthentikAdapter(dry_run=False, config={}), []

        def req(method, path, json=None):
            calls.append((method, path, json))
            return {"results": [{"pk": 7, "email": "Staff@x.com"}]}
        a._req = req
        a.apply(ChangeRecord(action="suspend", target="staff@x.com", after={"email": "staff@x.com"}))
        self.assertEqual(calls[-1], ("PATCH", "/api/v3/core/users/7/", {"is_active": False}))

    def test_dropped_change_leaves_the_queue_but_not_the_record(self):
        cr = ChangeRecord.objects.create(actor_email="a", area="t", action="x", target_system="portal", status="failed")
        self.client.post(f"/queue/{cr.pk}/drop/")
        self.assertNotContains(self.client.get("/queue/"), "t.x")
        self.assertTrue(ChangeRecord.objects.filter(pk=cr.pk, status="discarded").exists())

    def test_edit_forms_start_with_the_saved_values(self):
        ev = {"id": 5, "title": "Clinic", "kind": "clinic", "summary": "Bring questions", "scope": "all", "scope_id": "", "starts_at": "2099-03-01T10:00:00+00:00",
              "duration_minutes": 45, "host_name": "Isatu", "join_url": "https://j.test/1", "recording_url": ""}
        with mock.patch("access.portal_client.events", return_value={"events": [ev]}):
            r = self.client.get("/events/5/edit/")
        for v in ("Bring questions", "2099-03-01T10:00", "45", "Isatu", "https://j.test/1"):
            self.assertContains(r, f'value="{v}"')
        with mock.patch("access.portal_client.announcements", return_value={"announcements": [{"id": 2, "title": "T", "body": "Old text", "scope": "all", "status": "draft"}]}):
            self.assertEqual(self.client.get("/announcements/9/edit/").status_code, 404)


class GrantSafetyTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command("seed_roles", verbosity=0)
        self.u, self.admin = make_person("a@x.com")
        _, self.target = make_person("t@x.com")
        for perm in ("people.grant", "people.view", "learners.view"):
            Grant.objects.create(person=self.admin, permission=perm)
        self.client.force_login(self.u)

    def _grant(self, who, **data):
        return self.client.post(f"/people/{who.pk}/grant/", {"permission": "learners.view", "scope_type": "", "scope_id": "", **data}, follow=True)

    def test_nobody_can_give_or_take_more_than_they_hold(self):
        self.assertContains(self._grant(self.admin, permission="documents.view"), "that you hold yourself")
        self.assertFalse(perms.has_perm(self.admin, "documents.view"))
        self._grant(self.target)
        self.assertTrue(perms.has_perm(self.target, "learners.view"))
        r = self.client.post(f"/people/{self.admin.pk}/role/", {"role": Role.objects.get(name="Administrator").pk}, follow=True)
        self.assertContains(r, "were left out")
        self.assertFalse(perms.has_perm(self.admin, "audit.view"))

    def test_scoped_holder_can_only_pass_on_that_scope(self):
        Grant.objects.create(person=self.admin, permission="tutors.manage", scope_type="course", scope_id="online-safety")
        self._grant(self.target, permission="tutors.manage")
        self.assertFalse(perms.has_perm(self.target, "tutors.manage"))
        self._grant(self.target, permission="tutors.manage", scope_type="course", scope_id="online-safety")
        self.assertTrue(perms.has_perm(self.target, "tutors.manage", "course", "online-safety"))

    def test_bad_dates_and_scopes_are_refused(self):
        for bad in ({"expires_at": "soon"}, {"expires_at": "2020-01-01"}, {"scope_type": "galaxy", "scope_id": "x"}, {"scope_type": "course"}):
            self.assertEqual(self._grant(self.target, **bad).status_code, 200)
        self.assertEqual(self.target.grants.count(), 0)
        self.assertEqual(self.client.post(f"/people/{self.target.pk}/role/", {"role": "x"}).status_code, 302)

    def test_last_day_counts_in_full(self):
        self._grant(self.target, expires_at=timezone.localdate().isoformat())
        self.assertTrue(perms.has_perm(self.target, "learners.view"))

    def test_after_the_question_the_person_is_back_on_the_page_with_the_form(self):
        s = self.client.session
        s["oidc_login_at"] = 1
        s.save()
        page = f"/people/{self.target.pk}/"
        self.client.post(page + "grant/", {"permission": "learners.view"}, HTTP_REFERER="http://testserver" + page)
        r = self.client.post("/reauth/")
        self.assertRedirects(r, page)
        s = self.client.session
        s["oidc_login_at"], s["reauth_at"] = 1, 1
        s.save()
        self.client.post(page + "grant/", {"permission": "learners.view"}, HTTP_REFERER="https://evil.test/x")
        self.assertEqual(self.client.post("/reauth/")["Location"], "/")
