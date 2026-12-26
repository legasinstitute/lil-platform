"""Console views (Increment 1 — access core): dashboard, people, grants, roles, audit, action queue."""
from __future__ import annotations

import io
from datetime import date, datetime, time

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import academics, audit, catalogue, changes, perms, portal_client
from .models import AuditEntry, ChangeRecord, ConsoleSetting, Grant, Person, Role


def _ip(request):
    # Cloudflare sets CF-Connecting-IP itself. The first X-Forwarded-For entry can be written by the visitor, so it is not used.
    return request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get("REMOTE_ADDR")


def healthz(request):
    return HttpResponse("ok", content_type="text/plain")


def goodbye(request):
    return render(request, "console/goodbye.html", {})


def console_logout(request):
    """Fully sign out: clear the Console session AND the Cloudflare Access session, so the next visit
    starts again at the Cloudflare email login rather than silently re-authenticating."""
    from django.conf import settings
    from django.contrib.auth import logout as django_logout
    django_logout(request)
    if settings.REQUIRE_CF_ACCESS:
        team = settings.CF_ACCESS_TEAM_DOMAIN
        return redirect(f"https://{team}/cdn-cgi/access/logout")
    return redirect("goodbye")


def console_login(request):
    """With Cloudflare Access on, the gate already authenticated the user — send them to the dashboard.
    In local/dev (no CF Access), fall back to the authentik OIDC flow."""
    from django.conf import settings
    if settings.REQUIRE_CF_ACCESS:
        return redirect("dashboard")
    from mozilla_django_oidc.views import OIDCAuthenticationRequestView
    return OIDCAuthenticationRequestView.as_view()(request)


def login_required_person(view):
    def wrapped(request, *args, **kwargs):
        if request.person is None:
            return redirect("login")
        return view(request, *args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


@login_required_person
def dashboard(request):
    p = request.person
    unresolved = ChangeRecord.objects.filter(status__in=["failed", "pending"]).count() \
        if perms.has_perm(p, "console.settings.edit") or p.is_owner else 0
    overview, overview_offline = None, False
    if perms.has_perm(p, "learners.view"):
        try:
            overview = portal_client.overview()
        except portal_client.PortalUnavailable:
            overview_offline = True
    return render(request, "console/dashboard.html", {"unresolved": unresolved,
        "sees_all_work": perms.courses_for(p, "learners.view") is None,
        "overview": overview, "overview_offline": overview_offline})


# --- re-auth (high-risk gate) ---
@login_required_person
def reauth(request):
    if request.method == "POST":
        request.session["reauth_at"] = timezone.now().timestamp()
        audit.record(request.person.email, "console.reauth", "", {}, _ip(request))
        nxt = request.session.pop("reauth_next", "/")
        return redirect(nxt)
    return render(request, "console/reauth.html", {"next": request.session.get("reauth_next", "/")})


# --- People ---
@perms.require("people.view")
def people(request):
    audit.record(request.person.email, "people.view", "list", {}, _ip(request))
    rows = Person.objects.all()
    return render(request, "console/people.html", {"people": rows})


@perms.require("people.view")
def person_detail(request, pk):
    target = get_object_or_404(Person, pk=pk)
    audit.record(request.person.email, "people.view", f"person:{target.email}", {}, _ip(request))
    grants = list(target.grants.all())
    can_grant = perms.has_perm(request.person, "people.grant")
    return render(request, "console/person.html", {
        "target": target, "grants": grants, "can_grant": can_grant,
        "roles": Role.objects.all(), "catalogue_by_area": catalogue.by_area(), "scope_types": _scope_types()})


def _scope_types():
    from .models import SCOPE_TYPES
    return SCOPE_TYPES


@perms.require("people.invite")
@require_POST
def person_invite(request):
    email = (request.POST.get("email") or "").strip().lower()
    name = (request.POST.get("name") or "").strip()
    if not email or not name:
        messages.error(request, "Email and name are required.")
        return redirect("people")
    if Person.objects.filter(email__iexact=email).exists():
        messages.error(request, "That person already has access.")
        return redirect("people")
    try:
        validate_email(email)
    except ValidationError:
        messages.error(request, "Enter a valid email address.")
        return redirect("people")
    if len(name) > 160:
        messages.error(request, "That name is too long.")
        return redirect("people")
    p = Person.objects.create(email=email, name=name, invited_by=request.person.email)
    problem = _sync_access(request, email, name, "invite", "access_add")
    if problem:
        messages.warning(request, f"{name} is on the Console's list, but cannot sign in yet: {problem}. "
                                  "It waits in the queue. Until it is done, add the address to the Console's Access policy in Cloudflare.")
    else:
        messages.success(request, f"{name} can now sign in. No email is sent: give them the Console's address. Then choose their role below.")
    return redirect("person_detail", pk=p.pk)


def _sync_access(request, email, name, account_action, access_action):
    """Tell the systems at the door about a person. Returns what went wrong, or ''. The sign-in account is
    only changed when that link is set up: with Cloudflare Access on, the Console does not need it."""
    from django.conf import settings
    todo = [(access_action, "cloudflare")]
    if settings.ADAPTERS_DRY_RUN or (settings.AUTHENTIK_API_URL and settings.AUTHENTIK_API_TOKEN):
        todo.insert(0, (account_action, "authentik"))
    problems = []
    for action, system in todo:
        cr = changes.apply_change(request.person.email, "people", action, system, target=email,
                                  after={"email": email, "name": name}, ip=_ip(request))
        if cr.status != "applied":
            problems.append(cr.error or cr.status)
    return "; ".join(problems)


@perms.require("people.suspend")
@require_POST
def person_suspend(request, pk):
    target = get_object_or_404(Person, pk=pk)
    if target.is_owner:
        messages.error(request, "Owners cannot be suspended.")
        return redirect("person_detail", pk=pk)
    restoring = target.suspended_at is not None
    target.suspended_at = None if restoring else timezone.now()
    target.save(update_fields=["suspended_at"])
    audit.record(request.person.email, "people.restore" if restoring else "people.suspend", target.email, {}, _ip(request))
    problem = _sync_access(request, target.email, target.name, "restore" if restoring else "suspend",
                           "access_add" if restoring else "access_remove")
    did = f"{'Restored' if restoring else 'Suspended'} {target.name}."
    if problem:
        messages.warning(request, did + (" They cannot get past Cloudflare yet: " if restoring else
                         " The Console refuses them from now on. One step is left in the queue: ") + problem + ".")
    else:
        messages.success(request, did)
    return redirect("person_detail", pk=pk)


@perms.require("people.grant")
@require_POST
def grant_add(request, pk):
    target = get_object_or_404(Person, pk=pk)
    perm = request.POST.get("permission", "")
    if not catalogue.exists(perm):
        raise Http404
    if perm == "people.grant_owner" and not request.person.is_owner:
        messages.error(request, "Only an Owner can grant Owner.")
        return redirect("person_detail", pk=pk)
    scope_type = request.POST.get("scope_type", "")
    scope_id = (request.POST.get("scope_id") or "").strip()
    if scope_type not in dict(_scope_types()) or bool(scope_type) != bool(scope_id) or len(scope_id) > 80:
        messages.error(request, "Give both a scope and its id, or neither.")
        return redirect("person_detail", pk=pk)
    expires = None
    if request.POST.get("expires_at"):
        try:
            day = date.fromisoformat(request.POST["expires_at"])
            expires = timezone.make_aware(datetime.combine(day, time.max))  # the whole of the last day counts
        except ValueError:
            messages.error(request, "Give the last day as a date.")
            return redirect("person_detail", pk=pk)
        if expires < timezone.now():
            messages.error(request, "The last day is in the past.")
            return redirect("person_detail", pk=pk)
    if not perms.may_give(request.person, perm, scope_type, scope_id):
        messages.error(request, "You can only give permissions that you hold yourself.")
        return redirect("person_detail", pk=pk)
    g, created = Grant.objects.get_or_create(
        person=target, permission=perm, scope_type=scope_type, scope_id=scope_id,
        defaults={"granted_by": request.person.email, "expires_at": expires})
    if not created:
        messages.info(request, "That grant already exists.")
    else:
        audit.record(request.person.email, "people.grant", f"{target.email}:{perm}",
                     {"scope": f"{scope_type}:{scope_id}", "expires": expires.isoformat() if expires else None}, _ip(request))
        messages.success(request, f"Granted {perm}.")
    return redirect("person_detail", pk=pk)


@perms.require("people.grant")
@require_POST
def grant_remove(request, pk, gid):
    target = get_object_or_404(Person, pk=pk)
    g = get_object_or_404(Grant, pk=gid, person=target)
    perm = g.permission
    g.delete()
    audit.record(request.person.email, "people.grant.remove", f"{target.email}:{perm}", {}, _ip(request))
    messages.success(request, f"Removed {perm}.")
    return redirect("person_detail", pk=pk)


@perms.require("people.grant")
@require_POST
def role_apply(request, pk):
    target = get_object_or_404(Person, pk=pk)
    role = Role.objects.filter(pk=request.POST.get("role") if (request.POST.get("role") or "").isdigit() else 0).first()
    if not role:
        messages.error(request, "Pick a role.")
        return redirect("person_detail", pk=pk)
    added = held_back = 0
    for perm in role.permissions:
        if not perms.may_give(request.person, perm):
            held_back += 1
            continue
        _, created = Grant.objects.get_or_create(
            person=target, permission=perm, scope_type="", scope_id="",
            defaults={"granted_by": request.person.email, "from_role": role.name})
        added += 1 if created else 0
    audit.record(request.person.email, "people.role.apply", target.email,
                 {"role": role.name, "added": added, "held_back": held_back}, _ip(request))
    messages.success(request, f"Applied role {role.name} ({added} new grants)." + (
        f" {held_back} were left out: you can only give permissions that you hold yourself." if held_back else ""))
    return redirect("person_detail", pk=pk)


@perms.require("people.grant_owner")
@require_POST
def owner_toggle(request, pk):
    target = get_object_or_404(Person, pk=pk)
    if target.is_owner:
        if Person.objects.filter(is_owner=True).count() <= 1:
            messages.error(request, "The last Owner cannot be removed.")
            return redirect("person_detail", pk=pk)
        target.is_owner = False
    else:
        target.is_owner = True
    target.save(update_fields=["is_owner"])
    audit.record(request.person.email, "people.grant_owner",
                 target.email, {"is_owner": target.is_owner}, _ip(request))
    messages.success(request, f"{'Made' if target.is_owner else 'Removed'} Owner: {target.name}.")
    return redirect("person_detail", pk=pk)


# --- Roles ---
@perms.require("console.roles.edit")
def roles(request):
    return render(request, "console/roles.html", {"roles": Role.objects.all()})


# --- Audit ---
@perms.require("audit.view")
def audit_log(request):
    entries = AuditEntry.objects.all()[:500]
    ok, bad = audit.verify_chain()
    return render(request, "console/audit.html", {"entries": entries, "chain_ok": ok, "bad_seq": bad})


# --- Action queue ---
@perms.require("academics.view")
def academics_list(request):
    audit.record(request.person.email, "academics.view", "list", {}, _ip(request))
    return render(request, "console/academics.html", {
        "schools": academics.schools(), "counts": academics.counts()})


@perms.require("academics.view")
def academics_path(request, pid):
    p = academics.path_by_id(pid)
    if not p:
        raise Http404
    return render(request, "console/academics_path.html", {"p": p})


@perms.require("console.settings.edit")
def queue(request):
    items = ChangeRecord.objects.filter(status__in=["failed", "pending", "scheduled"])
    return render(request, "console/queue.html", {"items": items})


@perms.require("console.settings.edit")
@require_POST
def queue_retry(request, pk):
    cr = get_object_or_404(ChangeRecord, pk=pk)
    if cr.status not in ("failed", "pending"):
        messages.info(request, "That change is not waiting for a retry.")
        return redirect("queue")
    changes.retry(cr, _ip(request))
    if cr.status == "applied":
        messages.success(request, "Done.")
    else:
        messages.error(request, f"Still not done: {cr.error}")
    return redirect("queue")


@perms.require("console.settings.edit")
@require_POST
def queue_discard(request, pk):
    cr = get_object_or_404(ChangeRecord, pk=pk, status__in=["failed", "pending", "scheduled"])
    changes.discard(cr, request.person.email, _ip(request))
    messages.success(request, "Dropped.")
    return redirect("queue")


# --- Learners: live reads from the portal, exemption write through the pipeline (ADR 0004) ---


@perms.require("learners.view")
@require_GET
def learners_list(request):
    audit.record(request.person.email, "learners.view", "list", {}, _ip(request))
    q = (request.GET.get("q") or "").strip()
    try:
        page = int(request.GET.get("page", 1))
    except ValueError:
        page = 1
    limit, offline, data = 50, False, {}
    try:
        allowed = perms.courses_for(request.person, "learners.view")
        if allowed is None or allowed:
            data = portal_client.learners(q=q, limit=limit, offset=(page - 1) * limit, courses=",".join(sorted(allowed or [])))
    except portal_client.PortalUnavailable:
        offline = True
    total = data.get("total", 0)
    return render(request, "console/learners.html", {
        "learners": data.get("learners", []), "q": q, "page": page, "total": total,
        "has_prev": page > 1, "has_next": page * limit < total, "offline": offline,
        "may_exempt": perms.has_perm(request.person, "learners.exempt")})


def _in_reach(request, learner, perm):
    """A person whose permission is limited to some courses only reaches the learners of those courses."""
    allowed = perms.courses_for(request.person, perm)
    return allowed is None or any(e.get("course") in allowed for e in learner.get("enrolments", []))


@perms.require("learners.view")
@require_GET
def learner_detail(request, number):
    try:
        data = portal_client.learner(number)
    except portal_client.PortalUnavailable:
        return render(request, "console/learner.html", {"offline": True, "number": number})
    if not data.get("found") or not _in_reach(request, data, "learners.view"):
        raise Http404
    audit.record(request.person.email, "learners.view", number, {}, _ip(request))
    return render(request, "console/learner.html", {
        "L": data, "number": number,
        "may_exempt": perms.has_perm(request.person, "learners.exempt"),
        "may_moodle": perms.has_perm(request.person, "moodle.enrol"),
        "courses": academics.courses()})


@perms.require("learners.exempt")
@require_POST
def learner_exempt(request, number):
    on = request.POST.get("exempt") == "1"
    if perms.courses_for(request.person, "learners.exempt") is not None:
        raise Http404  # the exemption opens every path, so it needs the permission for everything
    cr = changes.apply_change(request.person.email, "learners", "set_exempt", "portal",
                              target=number, after={"number": number, "exempt": on,
                              "by": request.person.email}, ip=_ip(request))
    if cr.status == "applied":
        messages.success(request, f"Foundations exemption {'granted' if on else 'removed'} for {number}.")
    else:
        messages.error(request, f"Could not update exemption: {cr.error or cr.status}")
    return redirect("learner_detail", number=number)


# --- Live rosters: tutors, cohorts, events (read-only, live from the portal) ---
def _roster(request, fetch, template, key, area):
    audit.record(request.person.email, f"{area}.view", "list", {}, _ip(request))
    try:
        data = fetch()
        return render(request, template, {key: data.get(key, []), "offline": False})
    except portal_client.PortalUnavailable:
        return render(request, template, {key: [], "offline": True})


@perms.require("tutors.view")
@require_GET
def tutors_list(request):
    audit.record(request.person.email, "tutors.view", "list", {}, _ip(request))
    manage = perms.has_perm(request.person, "tutors.manage")
    try:
        tutors = portal_client.tutors(include_inactive=manage).get("tutors", [])
        offline = False
    except portal_client.PortalUnavailable:
        tutors, offline = [], True
    return render(request, "console/tutors.html", {
        "tutors": tutors, "offline": offline, "may_manage": manage,
        "guide_kinds": [("", "No guide"), ("live", "Live (Jitsi)"), ("recorded", "Recorded video")],
        "paths": academics.all_paths(), "courses": academics.courses()})


@perms.require("tutors.manage")
@require_GET
def tutor_form(request, tutor_id=None):
    current = {}
    if tutor_id:
        try:
            for t in portal_client.tutors(include_inactive=True).get("tutors", []):
                if str(t.get("id")) == str(tutor_id):
                    current = t
                    break
        except portal_client.PortalUnavailable:
            messages.error(request, "The learning-system link is offline.")
            return redirect("tutors")
    return render(request, "console/tutor_form.html", {"current": current, "tutor_id": tutor_id})


@perms.require("tutors.manage")
@require_POST
def tutor_save(request):
    after = {"name": (request.POST.get("name") or "").strip(), "email": (request.POST.get("email") or "").strip(),
             "headline": request.POST.get("headline", ""), "bio": request.POST.get("bio", ""),
             "contact": request.POST.get("contact", ""), "active": request.POST.get("active") != "0",
             "by": request.person.email}
    if request.POST.get("id"):
        after["id"] = request.POST.get("id")
    if "bio" not in request.POST:
        after.pop("bio")
    again = lambda: render(request, "console/tutor_form.html", {"current": after, "tutor_id": after.get("id")}, status=400)  # noqa: E731
    if not after["name"] or not after["email"]:
        messages.error(request, "Name and email are required.")
        return again()
    cr = changes.apply_change(request.person.email, "tutors", "tutor_save", "portal",
                              target=after["name"], after=after, ip=_ip(request))
    if cr.status != "applied":
        messages.error(request, f"Not saved: {cr.error or cr.status}")
        return again()
    messages.success(request, "Tutor saved.")
    return redirect("tutors")


@perms.require("tutors.manage")
@require_POST
def tutor_assign(request):
    after = {"tutor_id": request.POST.get("tutor_id"), "scope": request.POST.get("scope", "course"),
             "scope_id": (request.POST.get("scope_id") or "").strip(),
             "guide_kind": request.POST.get("guide_kind", ""), "guide_url": request.POST.get("guide_url", ""),
             "by": request.person.email}
    if not after["scope_id"]:
        messages.error(request, "Pick a course or path.")
        return redirect("tutors")
    allowed = perms.courses_for(request.person, "tutors.manage")
    if allowed is not None and not (after["scope"] == "course" and after["scope_id"] in allowed):
        messages.error(request, "You can only assign tutors to the courses you manage.")
        return redirect("tutors")
    cr = changes.apply_change(request.person.email, "tutors", "tutor_assign", "portal",
                              target=f"{after['tutor_id']}:{after['scope_id']}", after=after, ip=_ip(request))
    messages.success(request, "Assignment saved.") if cr.status == "applied" else \
        messages.error(request, f"Not saved: {cr.error or cr.status}")
    return redirect("tutors")


@perms.require("tutors.manage")
@require_POST
def tutor_unassign(request, assignment_id):
    cr = changes.apply_change(request.person.email, "tutors", "tutor_unassign", "portal",
                              target=str(assignment_id), after={"assignment_id": assignment_id, "by": request.person.email},
                              ip=_ip(request))
    messages.success(request, "Assignment removed.") if cr.status == "applied" else \
        messages.error(request, f"Not removed: {cr.error or cr.status}")
    return redirect("tutors")


@perms.require("cohorts.view")
@require_GET
def cohorts_list(request):
    return _roster(request, portal_client.cohorts, "console/cohorts.html", "cohorts", "cohorts")


@perms.require("events.view")
@require_GET
def events_list(request):
    audit.record(request.person.email, "events.view", "list", {}, _ip(request))
    try:
        events = portal_client.events().get("events", [])
        offline = False
    except portal_client.PortalUnavailable:
        events, offline = [], True
    return render(request, "console/events.html", {
        "events": events, "offline": offline,
        "may_manage": perms.has_perm(request.person, "events.manage"),
        "may_broadcast": perms.has_perm(request.person, "events.broadcast")})


@perms.require("moodle.enrol")
@require_POST
def learner_moodle(request, number):
    """Enrol or unenrol a learner in a Moodle course, applied to Moodle immediately via the pipeline."""
    action = "unenrol" if request.POST.get("action") == "unenrol" else "enrol"
    course = (request.POST.get("course") or "").strip()
    if not course:
        messages.error(request, "Pick a course.")
        return redirect("learner_detail", number=number)
    try:
        L = portal_client.learner(number)
    except portal_client.PortalUnavailable:
        messages.error(request, "The learning-system link is offline; can't resolve the learner right now.")
        return redirect("learner_detail", number=number)
    allowed = perms.courses_for(request.person, "moodle.enrol")
    if not L.get("found") or (allowed is not None and course not in allowed):
        raise Http404
    cr = changes.apply_change(request.person.email, "moodle", action, "moodle",
                              target=f"{number}:{course}",
                              after={"email": L.get("email"), "course": course}, ip=_ip(request))
    if cr.status == "applied":
        messages.success(request, f"{'Enrolled in' if action == 'enrol' else 'Unenrolled from'} {course} on Moodle.")
    else:
        messages.error(request, f"Moodle {action} did not complete: {cr.error or cr.status}")
    return redirect("learner_detail", number=number)


# --- Events: manage (create/edit/cancel) and broadcast from the Console (ADR 0004) ---
EVENT_KINDS = [("class", "Class"), ("clinic", "Help clinic"), ("qa", "Q&A"), ("talk", "Guest talk"), ("other", "Session")]
EVENT_SCOPES = [("all", "All learners"), ("path", "A path"), ("course", "A course"), ("cohort", "A cohort")]


@perms.require("events.manage")
@require_GET
def event_form(request, event_id=None):
    current = {}
    if event_id:
        try:
            for e in portal_client.events().get("events", []):
                if str(e.get("id")) == str(event_id):
                    current = e
                    break
        except portal_client.PortalUnavailable:
            messages.error(request, "The learning-system link is offline; can't load the event.")
            return redirect("events")
    return _event_page(request, current, event_id)


def _event_page(request, current, event_id, status=200):
    return render(request, "console/event_form.html", status=status, context={
        "current": current, "event_id": event_id, "kinds": EVENT_KINDS, "scopes": EVENT_SCOPES,
        "paths": academics.all_paths(), "courses": academics.courses()})


@perms.require("events.manage")
@require_POST
def event_save(request):
    after = {
        "title": (request.POST.get("title") or "").strip(),
        "kind": request.POST.get("kind", "class"),
        "summary": request.POST.get("summary", ""),
        "scope": request.POST.get("scope", "all"),
        "scope_id": request.POST.get("scope_id", "").strip(),
        "starts_at": request.POST.get("starts_at", ""),  # HTML datetime-local, naive -> made aware portal-side
        "duration_minutes": request.POST.get("duration_minutes", "60"),
        "host_name": request.POST.get("host_name", ""),
        "join_url": request.POST.get("join_url", ""),
        "recording_url": request.POST.get("recording_url", ""),
        "by": request.person.email,
    }
    eid = request.POST.get("id")
    if eid:
        after["id"] = eid
    if not after["title"] or not after["starts_at"]:
        messages.error(request, "Title and start time are required.")
        return _event_page(request, after, eid, 400)
    cr = changes.apply_change(request.person.email, "events", "event_save", "portal",
                              target=after["title"], after=after, ip=_ip(request))
    if cr.status != "applied":
        messages.error(request, f"Event not saved: {cr.error or cr.status}")
        return _event_page(request, after, eid, 400)
    messages.success(request, "Event saved.")
    return redirect("events")


@perms.require("events.manage")
@require_POST
def event_cancel(request, event_id):
    cr = changes.apply_change(request.person.email, "events", "event_cancel", "portal",
                              target=str(event_id), after={"id": event_id, "by": request.person.email}, ip=_ip(request))
    messages.success(request, "Event cancelled.") if cr.status == "applied" else \
        messages.error(request, f"Not cancelled: {cr.error or cr.status}")
    return redirect("events")


def _going_out(cr):
    r = cr.after.get("_result") or {}
    if "recipients" not in r:
        return "."
    if not r["recipients"]:
        return ", but no learner matches this audience yet."
    if not r.get("queued"):
        return " earlier today to the same learners, so nobody was emailed again."
    return f" to {r['queued']} learner{'s' if r['queued'] != 1 else ''}. The emails go out in small groups."


@perms.require("events.broadcast")
@require_POST
def event_broadcast(request, event_id):
    cr = changes.apply_change(request.person.email, "events", "event_broadcast", "portal",
                              target=str(event_id), after={"id": event_id, "by": request.person.email}, ip=_ip(request))
    messages.success(request, "Invitation sent" + _going_out(cr)) if cr.status == "applied" else \
        messages.error(request, f"Broadcast failed: {cr.error or cr.status}")
    return redirect("events")


# --- Announcements: draft, list and broadcast from the Console (ADR 0004) ---
ANN_SCOPES = EVENT_SCOPES  # same scoping as events


@perms.require("announcements.view")
@require_GET
def announcements_list(request):
    audit.record(request.person.email, "announcements.view", "list", {}, _ip(request))
    try:
        anns = portal_client.announcements().get("announcements", [])
        offline = False
    except portal_client.PortalUnavailable:
        anns, offline = [], True
    return render(request, "console/announcements.html", {
        "announcements": anns, "offline": offline,
        "may_draft": perms.has_perm(request.person, "announcements.draft"),
        "may_broadcast": perms.has_perm(request.person, "announcements.broadcast")})


@perms.require("announcements.draft")
@require_GET
def announcement_form(request, ann_id=None):
    current = {}
    if ann_id:
        try:
            current = next((a for a in portal_client.announcements().get("announcements", []) if str(a.get("id")) == str(ann_id)), {})
        except portal_client.PortalUnavailable:
            messages.error(request, "The learning-system link is offline; can't load the draft.")
            return redirect("announcements")
        if not current or current.get("status") == "sent":
            raise Http404
    return _announcement_page(request, current, ann_id)


def _announcement_page(request, current, ann_id, status=200):
    return render(request, "console/announcement_form.html", status=status, context={"current": current, "ann_id": ann_id,
        "scopes": ANN_SCOPES, "paths": academics.all_paths(), "courses": academics.courses()})


@perms.require("announcements.draft")
@require_POST
def announcement_save(request):
    after = {"title": (request.POST.get("title") or "").strip(), "body": (request.POST.get("body") or "").strip(),
             "scope": request.POST.get("scope", "all"), "scope_id": request.POST.get("scope_id", "").strip(),
             "by": request.person.email}
    if request.POST.get("id"):
        after["id"] = request.POST.get("id")
    if not after["title"] or not after["body"]:
        messages.error(request, "Title and message are required.")
        return _announcement_page(request, after, after.get("id"), 400)
    cr = changes.apply_change(request.person.email, "announcements", "announcement_save", "portal",
                              target=after["title"], after=after, ip=_ip(request))
    if cr.status != "applied":
        messages.error(request, f"Not saved: {cr.error or cr.status}")
        return _announcement_page(request, after, after.get("id"), 400)
    messages.success(request, "Announcement saved as a draft.")
    return redirect("announcements")


@perms.require("announcements.broadcast")
@require_POST
def announcement_broadcast(request, ann_id):
    cr = changes.apply_change(request.person.email, "announcements", "announcement_broadcast", "portal",
                              target=str(ann_id), after={"id": ann_id, "by": request.person.email}, ip=_ip(request))
    messages.success(request, "Announcement sent" + _going_out(cr)) if cr.status == "applied" else \
        messages.error(request, f"Broadcast failed: {cr.error or cr.status}")
    return redirect("announcements")


# --- Analytics: live aggregates from the learning system (ADR 0004, item 7) ---
@perms.require("analytics.view")
@require_GET
def analytics_view(request):
    audit.record(request.person.email, "analytics.view", "dashboard", {}, _ip(request))
    try:
        data = portal_client.analytics()
        offline = False
    except portal_client.PortalUnavailable:
        data, offline = {}, True
    courses = data.get("by_course", [])
    max_enrolled = max((c["enrolled"] for c in courses), default=0) or 1
    for c in courses:
        c["pct"] = round(100 * c["enrolled"] / max_enrolled)
        c["done_pct"] = round(100 * c["complete"] / c["enrolled"]) if c["enrolled"] else 0
    signups = data.get("signups", [])
    max_signups = max((s["n"] for s in signups), default=0) or 1
    for s in signups:
        s["pct"] = round(100 * s["n"] / max_signups)
    return render(request, "console/analytics.html", {
        "offline": offline, "totals": data.get("totals", {}), "courses": courses,
        "paths": data.get("by_path", []), "cohorts": data.get("cohorts", []), "signups": signups})


# --- Console settings: key/value config the CEO controls (ADR 0004) ---
@perms.require("console.settings.edit")
@require_GET
def settings_list(request):
    audit.record(request.person.email, "console.settings.view", "list", {}, _ip(request))
    return render(request, "console/settings.html", {
        "settings": ConsoleSetting.objects.order_by("key")})


@perms.require("console.settings.edit")
@require_POST
def setting_save(request):
    key = (request.POST.get("key") or "").strip()
    value = request.POST.get("value", "")
    if not key:
        messages.error(request, "A key is required.")
        return redirect("settings")
    obj, created = ConsoleSetting.objects.update_or_create(
        key=key, defaults={"value": value, "updated_by": request.person.email})
    audit.record(request.person.email, "console.settings.save", key,
                 {"created": created}, _ip(request))
    messages.success(request, f"Setting '{key}' {'added' if created else 'updated'}.")
    return redirect("settings")


@perms.require("console.settings.edit")
@require_POST
def setting_delete(request, key):
    n, _ = ConsoleSetting.objects.filter(key=key).delete()
    if n:
        audit.record(request.person.email, "console.settings.delete", key, {}, _ip(request))
        messages.success(request, f"Setting '{key}' removed.")
    return redirect("settings")


# --- Marking: a tutor reads the work a learner handed in on Moodle, and passes it or asks for more (ADR 0004) ---
WORK_STATES = [("submitted", "To mark"), ("revise", "More work needed"), ("passed", "Passed")]
WORK_PAGE = 50


@perms.require("learners.view")
@require_GET
def grading_queue(request):
    audit.record(request.person.email, "learners.view", "grading", {}, _ip(request))
    status = request.GET.get("status", "submitted")
    status = status if status in dict(WORK_STATES) else "submitted"
    page = max(1, int(request.GET["page"])) if request.GET.get("page", "").isdigit() and len(request.GET["page"]) < 6 else 1
    allowed = perms.courses_for(request.person, "learners.view")
    data, offline = {}, False
    if allowed is None or allowed:
        try:
            data = portal_client.submissions(status=status, courses=",".join(sorted(allowed or [])), limit=WORK_PAGE, offset=(page - 1) * WORK_PAGE)
        except portal_client.PortalUnavailable:
            offline = True
    total = data.get("total", len(data.get("submissions", [])))
    return render(request, "console/grading.html", {
        "subs": data.get("submissions", []), "status": status, "states": WORK_STATES, "offline": offline, "total": total,
        "page": page, "has_prev": page > 1, "has_next": page * WORK_PAGE < total})


def _work(request, sub_id, perm):
    """One piece of work this person may see, or 404. A tutor for one course cannot open another course's work by its number."""
    try:
        sub = portal_client.submission(sub_id)
    except portal_client.PortalRefused as exc:
        raise Http404 from exc
    allowed = perms.courses_for(request.person, perm)
    if allowed is not None and sub.get("course") not in allowed:
        raise Http404
    return sub


@perms.require("learners.view")
@require_GET
def grading_detail(request, sub_id):
    try:
        sub = _work(request, sub_id, "learners.view")
    except portal_client.PortalUnavailable:
        messages.error(request, "The live link to the learning system is not reachable right now.")
        return redirect("grading")
    audit.record(request.person.email, "learners.view", f"work:{sub_id}", {"learner": sub.get("student_number")}, _ip(request))
    return _work_page(request, sub)


def _work_page(request, sub, typed="", status=200):
    may = perms.courses_for(request.person, "learners.edit") if perms.has_perm(request.person, "learners.edit") else set()
    return render(request, "console/grading_detail.html", status=status, context={
        "s": sub, "typed": typed, "may_grade": sub.get("status") == "submitted" and (may is None or sub.get("course") in may)})


@perms.require("learners.view")
@require_GET
def grading_file(request, sub_id, file_id):
    """A learner's file, always as a download: it is never shown inside the Console."""
    try:
        sub = _work(request, sub_id, "learners.view")
        f = next((f for f in sub.get("files", []) if f.get("id") == file_id), None)
        if not f:
            raise Http404
        data = portal_client.submission_file(sub_id, file_id)
    except portal_client.PortalUnavailable as exc:
        messages.error(request, f"The file could not be fetched: {exc}")
        return redirect("grading_detail", sub_id=sub_id)
    audit.record(request.person.email, "learners.work_file", f"work:{sub_id}", {"file": f["name"]}, _ip(request))
    resp = FileResponse(io.BytesIO(data), as_attachment=True, filename=f["name"], content_type="application/octet-stream")
    resp["Content-Security-Policy"] = "default-src 'none'; sandbox"
    return resp


@perms.require("learners.edit")
@require_POST
def grade_submission(request, sub_id):
    result, notes = request.POST.get("result"), (request.POST.get("notes") or "").strip()
    try:
        sub = _work(request, sub_id, "learners.edit")
    except portal_client.PortalUnavailable:
        messages.error(request, "The live link to the learning system is not reachable right now. Nothing was marked.")
        return redirect("grading")
    if result not in ("passed", "revise") or (result == "revise" and not notes):
        messages.error(request, "Write what the learner should improve, so they know what to do next." if result == "revise"
                       else "Choose Pass or Ask for more work.")
        return _work_page(request, sub, notes, 400)
    cr = changes.apply_change(request.person.email, "learners", "submission_grade", "portal", target=str(sub_id),
                              after={"id": sub_id, "result": result, "notes": notes, "by": request.person.email}, ip=_ip(request))
    if cr.status != "applied":
        messages.error(request, f"Not marked: {cr.error or cr.status}")
        return _work_page(request, sub, notes, 409)
    messages.success(request, "Passed. The learner gets an email." if result == "passed" else "Sent back with your feedback. The learner gets an email.")
    return redirect("grading")
