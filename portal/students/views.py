import hmac
import json
import logging
import secrets
from datetime import datetime, timezone as dt_timezone
from urllib.parse import quote, urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.text import slugify
from django.views.decorators.http import require_GET, require_POST

from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.db.models import Q

from . import catalogue, certificates, cohorts as cohorts_mod, events as events_mod, paths, tutors as tutors_mod, vault
from .forms import DocumentForm, HelpReplyForm, HelpThreadForm, OnboardingForm, ProfileForm
from .models import AuditEvent, Certificate, Document, Enrolment, HelpThread, PathEnrolment, Student

log = logging.getLogger("students")


def client_ip(request):
    return request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get("REMOTE_ADDR")


def audit(request, action, student=None, detail=""):
    actor = request.user.email if request.user.is_authenticated else "system"
    AuditEvent.objects.create(actor=actor, action=action, student=student, detail=detail[:300], ip=client_ip(request))


def student_of(request):
    try:
        return request.user.student
    except Student.DoesNotExist:
        return Student.objects.create(user=request.user, sub=request.user.username)


def onboarded_required(view):
    @login_required
    def wrapped(request, *args, **kwargs):
        s = student_of(request)
        if not s.onboarded:
            return redirect("onboarding")
        request.student = s
        return view(request, *args, **kwargs)

    wrapped.__name__ = view.__name__
    return wrapped


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard" if student_of(request).onboarded else "onboarding")
    return render(request, "students/home.html", {"courses": catalogue.courses()})


def signup(request):
    """Choose how to create the account: Google (one tap) or email with a 6-digit code."""
    if request.user.is_authenticated:
        return redirect("home")
    return render(request, "students/signup.html")


def signup_email(request):
    # Clear any half-finished sign-up kept in the browser, then open the sign-up form.
    return redirect(f"{settings.IDP_URL}/flows/-/cancel/?next=" + quote("/if/flow/lil-learner-signup/", safe=""))


def logout_view(request):
    """Log out everywhere: this portal, Moodle, and the LIL account, then back to the portal home.

    GET is accepted too because Moodle's own "Log out" sends learners here; logging out is harmless."""
    id_token = request.session.get("oidc_id_token")
    logout(request)
    params = {"post_logout_redirect_uri": settings.PORTAL_URL + "/"}
    if id_token:
        params["id_token_hint"] = id_token
    end_session = f"{settings.OIDC_OP_LOGOUT_ENDPOINT}?{urlencode(params)}" if id_token else f"{settings.IDP_URL}/flows/-/default/invalidation/"
    resp = redirect(f"{settings.LEARN_URL}/lil/logout.php?" + urlencode({"return": end_session}))
    resp["Cache-Control"] = "no-store"
    return resp


@login_required
def onboarding(request):
    s = student_of(request)
    if s.onboarded:
        return redirect("dashboard")
    form = OnboardingForm(request.POST or None, instance=s)
    if request.method == "POST" and form.is_valid():
        s = form.save(commit=False)
        now = timezone.now()
        s.accepted_terms_at = s.accepted_privacy_at = s.onboarded_at = now
        s.save()
        audit(request, "onboarded", s)
        messages.success(request, f"Welcome to LIL, {s.display_name}. Your student number is {s.student_number}.")
        then = request.session.pop("after_onboarding", None) or ""
        if then.startswith("path:") and catalogue.path_by_id(then[5:]):
            return redirect("path_detail", path_id=then[5:])
        if then and catalogue.by_id(then):
            return redirect("course_detail", course_id=then)
        return redirect("dashboard")
    return render(request, "students/onboarding.html", {"form": form})


def _path_cards(student, ids=None):
    """Each path with the learner's progress in it, for the dashboard and the paths page."""
    done = paths.completed_ids(student)
    started = {e.course_id: e for e in student.enrolments.all()}
    joined = paths.joined_ids(student)
    cards = []
    for p in catalogue.all_paths():
        if ids is not None and p["id"] not in ids:
            continue
        ok, why, nxt = paths.path_state(student, p, done)
        n_done = sum(1 for cid in p["courses"] if cid in done)
        cards.append({"p": p, "joined": p["id"] in joined, "allowed": ok, "why": why, "rows": paths.rows(student, p, done, started),
                      "done": n_done, "total": len(p["courses"]), "complete": p["status"] == "open" and n_done == len(p["courses"]),
                      "next": catalogue.by_id(nxt) if nxt else None, "next_e": started.get(nxt) if nxt else None})
    return cards


@onboarded_required
def dashboard(request):
    s = request.student
    joined = paths.joined_ids(s)
    mine = _path_cards(s, joined)
    return render(request, "students/dashboard.html", {
        "s": s,
        "foundations": next(c for c in mine if c["p"]["id"] == paths.FOUNDATIONS) if catalogue.path_by_id(paths.FOUNDATIONS) else None,
        "career": [c for c in mine if c["p"]["id"] != paths.FOUNDATIONS],
        "foundations_done": paths.foundations_done(s),
        "recommended": catalogue.recommend_paths(s, joined),
        "doc_count": s.documents.count(),
        "certs": list(s.certificates.all()),
        "events": events_mod.split_upcoming_past(s)[0][:3],
        "news": events_mod.news_for(s),
        "cohort": cohorts_mod.for_student(s),
    })


@onboarded_required
def paths_list(request):
    cards = _path_cards(request.student)
    schools = []
    for c in cards:
        if c["p"]["school"] not in [x[0] for x in schools]:
            schools.append((c["p"]["school"], []))
        schools[[x[0] for x in schools].index(c["p"]["school"])][1].append(c)
    return render(request, "students/paths.html", {"schools": schools, "foundations_done": paths.foundations_done(request.student)})


@onboarded_required
def courses(request):
    return redirect("paths")


@onboarded_required
def path_detail(request, path_id):
    if not catalogue.path_by_id(path_id):
        raise Http404
    card = _path_cards(request.student, {path_id})[0]
    return render(request, "students/path.html", {"card": card, "p": card["p"]})


@require_POST
@onboarded_required
def join_path(request, path_id):
    p = catalogue.path_by_id(path_id)
    if not p:
        raise Http404
    if p["status"] != "open":
        messages.error(request, "This path is being written and is not open yet.")
    elif path_id != paths.FOUNDATIONS:
        _, created = PathEnrolment.objects.get_or_create(student=request.student, path_id=path_id)
        if created:
            audit(request, "path_joined", request.student, path_id)
            messages.success(request, f"You joined {p['title']}." + ("" if paths.foundations_done(request.student)
                                                                     else " Its courses open when you finish the Foundations path."))
    return redirect("path_detail", path_id=path_id)


@require_POST
@onboarded_required
def leave_path(request, path_id):
    n, _ = PathEnrolment.objects.filter(student=request.student, path_id=path_id).delete()
    if n:
        audit(request, "path_left", request.student, path_id)
        messages.success(request, "You left the path. Your progress in its courses is kept.")
    return redirect("paths")


@onboarded_required
def course_detail(request, course_id):
    c = catalogue.by_id(course_id)
    if not c:
        raise Http404
    e = request.student.enrolments.filter(course_id=course_id).first()
    ok, why = paths.can_start(request.student, course_id)
    from . import labkeys
    return render(request, "students/course.html", {"c": c, "e": e, "allowed": ok or e is not None, "why": why,
                                                    "lab_key": labkeys.lab_key(request.student),
                                                    "tutors": tutors_mod.for_course(course_id),
                                                    "in_paths": catalogue.paths_for_course(course_id),
                                                    "handed_in": request.student.submissions.filter(course_id=course_id)[:100]})


@onboarded_required
def tutors(request):
    return render(request, "students/tutors.html", {"directory": tutors_mod.directory()})


@onboarded_required
def cohort(request):
    c = cohorts_mod.for_student(request.student)
    if not c:
        return render(request, "students/cohort.html", {"cohort": None})
    path = catalogue.path_by_id(c.path_id) if c.path_id else None
    return render(request, "students/cohort.html", {
        "cohort": c, "path": path,
        "mates": cohorts_mod.members(c),
        "events": [e for e in events_mod.split_upcoming_past(request.student)[0]
                   if e.scope == "cohort" and e.scope_id == str(c.pk)],
    })


# ---- Help desk ---------------------------------------------------------------
def _course_choices(student):
    out = []
    for cid in student.enrolments.values_list("course_id", flat=True):
        c = catalogue.by_id(cid)
        if c:
            out.append((cid, c["title"]))
    return out


@onboarded_required
def help_home(request):
    s = request.student
    staff = request.user.is_staff
    form = HelpThreadForm(request.POST or None, course_choices=_course_choices(s))
    if request.method == "POST" and form.is_valid():
        t = HelpThread.objects.create(student=s, subject=form.cleaned_data["subject"],
                                      course_id=form.cleaned_data["course_id"])
        t.replies.create(author_email=request.user.email, author_name=s.display_name,
                         from_staff=False, body=form.cleaned_data["body"])
        audit(request, "help_thread_opened", s, f"{t.pk}")
        messages.success(request, "Your question has been sent. A tutor will reply here.")
        return redirect("help_thread", pk=t.pk)
    mine = list(s.help_threads.all())
    queue = list(HelpThread.objects.exclude(status="closed").select_related("student")) if staff else []
    return render(request, "students/help.html", {"form": form, "mine": mine, "queue": queue, "staff": staff})


@onboarded_required
def help_thread(request, pk):
    s = request.student
    staff = request.user.is_staff
    t = get_object_or_404(HelpThread, pk=pk)
    if t.student_id != s.id and not staff:
        raise Http404
    form = HelpReplyForm(request.POST or None)
    if request.method == "POST":
        if "close" in request.POST:
            t.status = "closed"; t.save(update_fields=["status", "updated_at"])
            audit(request, "help_thread_closed", t.student, f"{t.pk}")
            messages.success(request, "Marked as resolved.")
            return redirect("help_thread", pk=t.pk)
        if form.is_valid():
            t.replies.create(author_email=request.user.email, author_name=(s.display_name if not staff else request.user.email),
                             from_staff=staff, body=form.cleaned_data["body"])
            t.status = "answered" if staff else "open"
            t.save(update_fields=["status", "updated_at"])
            audit(request, "help_reply", t.student, f"{t.pk} {'staff' if staff else 'learner'}")
            return redirect("help_thread", pk=t.pk)
    c = catalogue.by_id(t.course_id) if t.course_id else None
    return render(request, "students/help_thread.html", {"t": t, "form": form, "staff": staff, "course": c,
                                                         "replies": list(t.replies.all())})


def learn_link(course_id):
    return f"{settings.LEARN_URL}/lil/start.php?wantsurl=" + quote(f"/lil/enrol.php?course={course_id}", safe="")


@require_POST
@onboarded_required
def start_course(request, course_id):
    if not catalogue.by_id(course_id):
        raise Http404
    e = request.student.enrolments.filter(course_id=course_id).first()
    if e is None:
        ok, why = paths.can_start(request.student, course_id)
        if not ok:
            messages.error(request, why)
            return redirect("course_detail", course_id=course_id)
        if not request.POST.get("ready"):
            return redirect("course_detail", course_id=course_id)
        e = Enrolment.objects.create(student=request.student, course_id=course_id, setup_confirmed_at=timezone.now())
    e.save()  # updates last_opened_at
    return redirect(learn_link(course_id))


@login_required
def go(request, course_id):
    """Start a course from a link on legasinstitute.com: sign in, enrol (first time only), then open the course."""
    if not catalogue.by_id(course_id):
        raise Http404
    s = student_of(request)
    if not s.onboarded:
        request.session["after_onboarding"] = course_id
        return redirect("onboarding")
    if s.enrolments.filter(course_id=course_id).exists():
        return redirect(learn_link(course_id))
    return redirect("course_detail", course_id=course_id)  # requirements and computer setup first


@csrf_exempt
@require_POST
def internal_task_verify(request):
    """Moodle asks whether a pasted task code is right for this learner and Task step."""
    if not _internal_ok(request):
        raise Http404
    from . import labkeys
    try:
        d = json.loads(request.body)
    except ValueError:
        return JsonResponse({"error": "bad json"}, status=400)
    s = Student.objects.filter(user__email__iexact=d.get("email", "")).first()
    check = catalogue.task_check(d.get("task", ""))
    if not s or not check:
        return JsonResponse({"ok": False, "reason": "unknown learner or task"})
    ok = labkeys.verify(s, check, d.get("code", ""))
    return JsonResponse({"ok": ok, "check": check,
                         "reason": "" if ok else f"That code does not match. Run lil-check {check} again and copy the task code it prints."})


@login_required
def go_path(request, path_id):
    """Open a path from a link on legasinstitute.com, after sign-in and enrolment."""
    if not catalogue.path_by_id(path_id):
        raise Http404
    if not student_of(request).onboarded:
        request.session["after_onboarding"] = "path:" + path_id
        return redirect("onboarding")
    return redirect("path_detail", path_id=path_id)


@onboarded_required
def profile(request):
    s = request.student
    form = ProfileForm(request.POST or None, instance=s)
    if request.method == "POST" and form.is_valid():
        form.save()
        audit(request, "profile_updated", s)
        messages.success(request, "Your profile is saved.")
        return redirect("profile")
    return render(request, "students/profile.html", {"form": form, "s": s})


@onboarded_required
def my_data(request):
    s = request.student
    data = {
        "student_number": s.student_number,
        "email": request.user.email,
        "profile": {f.name: str(getattr(s, f.name)) for f in Student._meta.fields if f.name not in ("id", "user", "sub")},
        "paths": [{"path": pe.path_id, "joined": pe.joined_at.isoformat()} for pe in s.path_enrolments.all()],
        "courses": [{"course": e.course_id, "started": e.started_at.isoformat(), "percent": e.percent,
                     "completed": e.completed_at.isoformat() if e.completed_at else None} for e in s.enrolments.all()],
        "documents": [{"kind": d.kind, "title": d.title, "issuer": d.issuer, "year": d.year, "file": d.original_name,
                       "uploaded": d.uploaded_at.isoformat(), "verified": d.verified} for d in s.documents.all()],
        "handed_in_work": [{"task": w.title or w.module_id, "course": w.course_id, "attempt": w.attempt, "handed_in": w.submitted_at.isoformat(),
                            "write_up": w.notes, "files": [f["name"] for f in w.files], "result": w.status, "feedback": w.grade_notes}
                           for w in s.submissions.all()],
    }
    audit(request, "data_exported", s)
    resp = HttpResponse(json.dumps(data, indent=2), content_type="application/json")
    resp["Content-Disposition"] = f'attachment; filename="lil-my-data-{s.student_number}.json"'
    return resp


@require_POST
@onboarded_required
def request_deletion(request):
    s = request.student
    for d in s.documents.all():
        vault.delete(d.stored_name)
    s.documents.all().delete()
    s.deletion_requested_at = timezone.now()
    s.save()
    audit(request, "deletion_requested", s, "documents removed; account removal queued for an administrator")
    messages.success(request, "Your documents are deleted and your account deletion request is recorded. "
                              "An administrator will remove your LIL account within 30 days.")
    return redirect("profile")


@onboarded_required
def documents(request):
    s = request.student
    form = DocumentForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        if s.documents.count() >= settings.DOC_MAX_COUNT:
            form.add_error(None, f"You can keep up to {settings.DOC_MAX_COUNT} documents. Delete one first.")
        else:
            up = form.cleaned_data["file"]
            raw = up.read(settings.DOC_MAX_BYTES + 1)
            try:
                ctype, data = vault.clean(raw)
                stored, digest = vault.store(data)
            except ValidationError as exc:
                form.add_error("file", exc)
            else:
                d = Document.objects.create(
                    student=s, kind=form.cleaned_data["kind"], title=form.cleaned_data["title"],
                    issuer=form.cleaned_data["issuer"], year=form.cleaned_data["year"],
                    original_name=up.name[:200], content_type=ctype, size=len(data), sha256=digest, stored_name=stored)
                audit(request, "document_uploaded", s, f"{d.pk} {d.kind}")
                messages.success(request, "Document saved. Thank you: we will use it to suggest the right courses.")
                return redirect("documents")
    return render(request, "students/documents.html", {"form": form, "docs": s.documents.all(), "s": s})


@login_required
@require_GET
def document_file(request, pk):
    d = get_object_or_404(Document, pk=pk)
    own = hasattr(request.user, "student") and d.student_id == request.user.student.pk
    if not own and not request.user.is_staff:
        raise Http404
    if not own:
        audit(request, "document_viewed_by_staff", d.student, f"{d.pk} {d.kind}")
    ext = vault.ALLOWED.get(d.content_type, "")
    resp = HttpResponse(vault.load(d.stored_name), content_type=d.content_type)
    resp["Content-Disposition"] = f'attachment; filename="{d.student.student_number}-{d.pk}{ext}"'
    resp["Cache-Control"] = "no-store"
    return resp


@require_POST
@onboarded_required
def document_delete(request, pk):
    d = get_object_or_404(Document, pk=pk, student=request.student)
    vault.delete(d.stored_name)
    audit(request, "document_deleted", request.student, f"{d.pk} {d.kind}")
    d.delete()
    messages.success(request, "Document deleted.")
    return redirect("documents")


@require_GET
def internal_learner(request):
    """Server-to-server, for Moodle: is this learner onboarded, and what are their names? Never reachable publicly."""
    if not _internal_ok(request):
        raise Http404
    email = request.GET.get("email", "").strip()
    s = Student.objects.filter(user__email__iexact=email).select_related("user").first() if email else None
    if not s:
        return JsonResponse({"found": False, "onboarded": False})
    return JsonResponse({"found": True, "onboarded": s.onboarded, "student_number": s.student_number,
                         "first_name": s.first_name, "last_name": s.last_name, "country": s.country, "city": s.city})


@require_GET
def whoami(request):
    """For the public website header: is the visitor signed in, and what do we call them? First name only."""
    origin = request.headers.get("Origin", "")
    signed_in = request.user.is_authenticated
    s = student_of(request) if signed_in else None
    resp = JsonResponse({"signed_in": signed_in, "name": s.display_name if s and s.onboarded else "",
                         "onboarded": bool(s and s.onboarded)})
    if origin in settings.SITE_ORIGINS:
        resp["Access-Control-Allow-Origin"] = origin
        resp["Access-Control-Allow-Credentials"] = "true"
    resp["Vary"] = "Origin, Cookie"
    resp["Cache-Control"] = "private, no-store"
    return resp


def _internal_ok(request):
    key = request.headers.get("X-LIL-Key", "")
    return "HTTP_CF_CONNECTING_IP" not in request.META and hmac.compare_digest(key, settings.INTERNAL_KEY)


def _int_param(request, name, default, lo=0, hi=None):
    """Parse a query-string int defensively: bad input falls back to default, then clamps to [lo, hi]."""
    try:
        v = int(request.GET.get(name, default))
    except (TypeError, ValueError):
        v = default
    v = max(lo, v)
    return min(v, hi) if hi is not None else v


def _json_or_empty(body):
    """Parse a JSON request body, treating empty or malformed input as {} so field validation (not a
    500) decides the outcome."""
    try:
        data = json.loads(body or "{}")
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


@require_GET
def internal_may_start(request):
    """For Moodle's lil/enrol.php: may this learner start this course? Never reachable publicly."""
    if not _internal_ok(request):
        raise Http404
    s = Student.objects.filter(user__email__iexact=request.GET.get("email", "").strip()).first()
    course_id = request.GET.get("course", "")
    if not s or not s.onboarded:
        return JsonResponse({"allowed": False, "reason": "Complete your enrolment first.", "where": settings.PORTAL_URL + "/onboarding/"})
    if s.enrolments.filter(course_id=course_id).exists():
        return JsonResponse({"allowed": True})
    ok, why = paths.can_start(s, course_id)
    if ok:
        return JsonResponse({"allowed": False, "reason": "Set up your computer first.", "where": f"{settings.PORTAL_URL}/courses/{course_id}/"})
    return JsonResponse({"allowed": False, "reason": why, "where": f"{settings.PORTAL_URL}/courses/{course_id}/"})


@csrf_exempt
@require_POST
def internal_progress(request):
    """Moodle reports a learner's course progress (percentage of activities completed)."""
    if not _internal_ok(request):
        raise Http404
    try:
        data = json.loads(request.body)
    except ValueError:
        return JsonResponse({"ok": False}, status=400)
    updated = 0
    for item in data.get("items", [])[:500]:
        s = Student.objects.filter(user__email__iexact=str(item.get("email", "")).strip()).first()
        cid = str(item.get("course", ""))
        if not s or not catalogue.by_id(cid):
            continue
        pct = max(0, min(100, int(item.get("percent") or 0)))
        e, _ = Enrolment.objects.get_or_create(student=s, course_id=cid)
        e.percent = pct
        just_completed = pct >= 100 and not e.completed_at
        if just_completed:
            e.completed_at = timezone.now()
        Enrolment.objects.filter(pk=e.pk).update(percent=e.percent, completed_at=e.completed_at)
        if just_completed:
            for cert in certificates.issue_for_completions(s):
                audit(request, "certificate_issued", s, f"{cert.kind}:{cert.subject_id}:{cert.code}")
        updated += 1
    return JsonResponse({"ok": True, "updated": updated})


# ---- Certificates: public verification, PDF, Open Badges (no login — a credential is shareable) ----
def _cert_or_404(code):
    return get_object_or_404(Certificate, code=(code or "").strip().upper())


@require_GET
def verify(request, code=None):
    """Public verification. /verify/ is the lookup form; /verify/<code>/ shows the result."""
    if not code:
        q = (request.GET.get("code") or "").strip()
        if q:
            return redirect("verify_code", code=q.upper())
        return render(request, "students/verify.html", {})
    cert = Certificate.objects.filter(code=code.strip().upper()).first()
    return render(request, "students/verify.html", {"code": code.strip().upper(), "cert": cert,
                                                     "looked_up": True})


@require_GET
def verify_json(request, code):
    cert = Certificate.objects.filter(code=code.strip().upper()).first()
    if not cert:
        return JsonResponse({"valid": False, "found": False}, status=404)
    return JsonResponse({"valid": cert.valid, "found": True, "code": cert.code,
                         "kind": cert.get_kind_display(), "recipient": cert.recipient_name,
                         "subject": cert.subject_title, "subject_type": cert.subject_type,
                         "issued_on": cert.issued_at.date().isoformat(),
                         "revoked": not cert.valid, "reason": cert.revoked_reason or ""})


@require_GET
def certificate_pdf(request, code):
    cert = _cert_or_404(code)
    resp = HttpResponse(certificates.pdf(cert), content_type="application/pdf")
    resp["Content-Disposition"] = f'inline; filename="LIL-certificate-{cert.code}.pdf"'
    return resp


@require_GET
def badge_assertion(request, code):
    cert = _cert_or_404(code)
    return JsonResponse(certificates.assertion_json(cert))


@require_GET
def badge_issuer(request):
    return JsonResponse(certificates.issuer_json())


@require_GET
def badge_class(request, subject_type, subject_id):
    cert = Certificate.objects.filter(subject_type=subject_type, subject_id=subject_id).first()
    if not cert:
        raise Http404
    return JsonResponse(certificates.badgeclass_json(cert))


# ---- Live sessions (events) --------------------------------------------------
@onboarded_required
def events(request):
    upcoming, past = events_mod.split_upcoming_past(request.student)
    return render(request, "students/events.html", {
        "upcoming": upcoming, "past": past,
        "feed_url": request.build_absolute_uri("/calendar/" + events_mod.feed_token(request.student) + ".ics"),
    })


@onboarded_required
def event_detail(request, pk):
    from .models import Event
    e = get_object_or_404(Event, pk=pk)
    if e not in events_mod.visible_to(request.student):
        raise Http404
    return render(request, "students/event.html", {"e": e})


@require_GET
def calendar_feed(request, token):
    """Public, tokened iCalendar subscription for one learner's sessions."""
    s = events_mod.student_from_token(token)
    if not s:
        raise Http404
    ics = events_mod.ical_for(s, settings.SITE_URL)
    resp = HttpResponse(ics, content_type="text/calendar; charset=utf-8")
    resp["Content-Disposition"] = 'inline; filename="lil-sessions.ics"'
    return resp


def healthz(request):
    return HttpResponse("ok", content_type="text/plain")


def privacy(request):
    return render(request, "students/privacy.html")


def terms(request):
    return render(request, "students/terms.html")


# ============================================================================
# Console internal API — live reads/writes for the LIL Console (ADR 0004).
# Server-to-server over the private network only (X-LIL-Key, no CF-Connecting-IP).
# ============================================================================
def _learner_card(s):
    done = s.enrolments.filter(completed_at__isnull=False).count()
    total = s.enrolments.count()
    cohort = s.cohort_memberships.select_related("cohort").first()
    return {"student_number": s.student_number, "name": s.display_name, "email": s.user.email if s.user_id else "",
            "onboarded": s.onboarded, "country": s.country, "city": s.city,
            "foundations_exempt": s.foundations_exempt, "courses_enrolled": total, "courses_complete": done,
            "cohort": cohort.cohort.name if cohort else "", "joined": s.onboarded_at.isoformat() if s.onboarded_at else None}


@require_GET
def internal_console_overview(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Cohort, Event, TaskSubmission, Tutor
    return JsonResponse({
        "learners": Student.objects.count(),
        "onboarded": Student.objects.filter(onboarded_at__isnull=False).count(),
        "enrolments": Enrolment.objects.count(),
        "completions": Enrolment.objects.filter(completed_at__isnull=False).count(),
        "certificates": Certificate.objects.filter(revoked_at__isnull=True).count(),
        "cohorts": Cohort.objects.filter(active=True).count(),
        "tutors": Tutor.objects.filter(active=True).count(),
        "events_upcoming": Event.objects.filter(starts_at__gte=timezone.now(), cancelled_at__isnull=True).count(),
        "to_mark": TaskSubmission.objects.filter(status="submitted").count(),
        "help_open": HelpThread.objects.exclude(status="closed").count(),
    })


@require_GET
def internal_console_learners(request):
    if not _internal_ok(request):
        raise Http404
    q = (request.GET.get("q") or "").strip()
    limit = _int_param(request, "limit", 50, lo=1, hi=200)
    offset = _int_param(request, "offset", 0, lo=0)
    qs = Student.objects.select_related("user").order_by("-onboarded_at", "student_number")
    if q:
        qs = qs.filter(Q(student_number__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
                       | Q(user__email__icontains=q))
    courses = [c for c in (request.GET.get("courses") or "").split(",") if c]
    if courses:  # the viewer only covers these courses
        qs = qs.filter(pk__in=Enrolment.objects.filter(course_id__in=courses).values("student_id"))
    total = qs.count()
    rows = [_learner_card(s) for s in qs[offset:offset + limit]]
    return JsonResponse({"total": total, "limit": limit, "offset": offset, "learners": rows})


@require_GET
def internal_console_learner(request):
    if not _internal_ok(request):
        raise Http404
    s = Student.objects.filter(student_number=(request.GET.get("number") or "").strip()).select_related("user").first()
    if not s:
        return JsonResponse({"found": False}, status=404)
    enrolments = [{"course": e.course_id, "title": (catalogue.by_id(e.course_id) or {}).get("title", e.course_id),
                   "percent": e.percent, "complete": e.completed_at is not None} for e in s.enrolments.all()]
    certs = [{"code": c.code, "kind": c.get_kind_display(), "subject": c.subject_title, "valid": c.valid}
             for c in s.certificates.all()]
    cohort = s.cohort_memberships.select_related("cohort").first()
    card = _learner_card(s)
    card.update({"found": True, "full_name": s.full_name, "enrolments": enrolments, "certificates": certs,
                 "paths_joined": list(s.path_enrolments.values_list("path_id", flat=True)),
                 "cohort": cohort.cohort.name if cohort else "", "help_threads": s.help_threads.count(),
                 "foundations_exempt_by": s.foundations_exempt_by})
    return JsonResponse(card)


@csrf_exempt
@require_POST
def internal_console_exempt(request):
    if not _internal_ok(request):
        raise Http404
    body = _json_or_empty(request.body)
    s = Student.objects.filter(student_number=(body.get("number") or "").strip()).first()
    if not s:
        return JsonResponse({"ok": False, "error": "no such learner"}, status=404)
    on = bool(body.get("exempt", True))
    s.foundations_exempt = on
    s.foundations_exempt_by = body.get("by", "console") if on else ""
    s.save(update_fields=["foundations_exempt", "foundations_exempt_by"])
    AuditEvent.objects.create(actor=body.get("by", "console"),
                              action="foundations_exempted" if on else "foundations_exemption_removed", student=s)
    return JsonResponse({"ok": True, "foundations_exempt": s.foundations_exempt})


@require_GET
def internal_console_tutors(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Tutor
    include_inactive = request.GET.get("all") == "1"
    qs = Tutor.objects.all() if include_inactive else Tutor.objects.filter(active=True)
    rows = []
    for t in qs.select_related("user").prefetch_related("assignments"):
        rows.append({"id": t.pk, "name": t.name, "headline": t.headline, "bio": t.bio, "contact": t.contact,
                     "email": t.user.email if t.user_id else "", "active": t.active,
                     "covers": [{"id": a.pk, "scope": a.scope, "scope_id": a.scope_id,
                                 "guide_kind": a.guide_kind, "guide_url": a.guide_url}
                                for a in t.assignments.all()]})
    return JsonResponse({"tutors": rows})


@require_GET
def internal_console_cohorts(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Cohort
    rows = [{"id": c.pk, "name": c.name, "path_id": c.path_id, "members": c.member_count,
             "starts_on": c.starts_on.isoformat() if c.starts_on else None, "active": c.active}
            for c in Cohort.objects.all()]
    return JsonResponse({"cohorts": rows})


@require_GET
def internal_console_events(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Event
    rows = [{"id": e.pk, "title": e.title, "kind": e.kind, "summary": e.summary, "scope": e.scope, "scope_id": e.scope_id,
             "starts_at": e.starts_at.isoformat(), "duration_minutes": e.duration_minutes, "host_name": e.host_name,
             "join_url": e.join_url, "recording_url": e.recording_url,
             "cancelled": e.cancelled, "has_recording": bool(e.recording_url)}
            for e in Event.objects.order_by("-starts_at")[:200]]
    return JsonResponse({"events": rows})


# --- Console event management: create/update, cancel, broadcast (ADR 0004) ---
def _scope_recipients(scope, scope_id):
    """Emails of the onboarded learners a given scope targets (all / path / course / cohort)."""
    from .models import CohortMembership
    qs = Student.objects.filter(onboarded_at__isnull=False, deletion_requested_at__isnull=True).select_related("user").exclude(user__email="")
    if scope == "path" and scope_id != paths.FOUNDATIONS:  # everyone is on Foundations
        qs = qs.filter(path_enrolments__path_id=scope_id)
    elif scope == "course":
        qs = qs.filter(enrolments__course_id=scope_id)
    elif scope == "cohort":
        ids = CohortMembership.objects.filter(cohort_id=scope_id).values_list("student_id", flat=True)
        qs = qs.filter(pk__in=list(ids))
    return list(qs.values_list("user__email", flat=True).distinct())


def _refuse(reason, status=400):
    return JsonResponse({"ok": False, "error": str(reason)}, status=status)


def _pk(value):
    """A record number from a request, or 0 (which matches nothing) when it is not a number."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _text(b, key, default=""):
    v = b.get(key, default)
    return v.strip() if isinstance(v, str) else ("" if v is None else str(v))


def _scope_problem(scope, scope_id):
    """Why this audience cannot be used, or '' when it can. A wrong id would otherwise reach nobody, silently."""
    from .models import Cohort
    if scope == "all":
        return "Leave the id empty when it is for all learners." if scope_id else ""
    if scope == "path":
        return "" if catalogue.path_by_id(scope_id) else f"There is no path with the id '{scope_id}'."
    if scope == "course":
        return "" if catalogue.by_id(scope_id) else f"There is no course with the id '{scope_id}'."
    if scope == "cohort":
        return "" if Cohort.objects.filter(pk=_pk(scope_id)).exists() else f"There is no cohort with the id '{scope_id}'."
    return "Pick who it is for."


def _model_problem(obj, exclude=()):
    """The first thing wrong with a record before it is saved, in words a person can act on."""
    try:
        obj.full_clean(exclude=list(exclude))
    except ValidationError as exc:
        field, errors = next(iter(exc.message_dict.items()))
        return (errors[0] if field == "__all__" else f"{field.replace('_', ' ').capitalize()}: {errors[0]}")
    for f in ("join_url", "recording_url", "guide_url"):
        if getattr(obj, f, "") and not getattr(obj, f).startswith("https://"):
            return f"{f.replace('_', ' ').capitalize()}: use a link that starts with https://"
    return ""


def _event_recipients(ev):
    return _scope_recipients(ev.scope, ev.scope_id)


@csrf_exempt
@require_POST
def internal_console_event_save(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Event
    b = _json_or_empty(request.body)
    minutes = _pk(b.get("duration_minutes", 60))
    if not 5 <= minutes <= 600:
        return _refuse("Duration: give 5 to 600 minutes.")
    fields = dict(title=_text(b, "title"), kind=_text(b, "kind", "class"), summary=_text(b, "summary"),
                  scope=_text(b, "scope", "all"), scope_id=_text(b, "scope_id"), duration_minutes=minutes,
                  host_name=_text(b, "host_name"), join_url=_text(b, "join_url"), recording_url=_text(b, "recording_url"))
    try:
        starts = parse_datetime(_text(b, "starts_at"))
    except ValueError:
        starts = None
    if starts and timezone.is_naive(starts):
        starts = timezone.make_aware(starts)
    if not fields["title"] or not starts:
        return _refuse("Give a title and a start time.")
    fields["starts_at"] = starts
    why = _scope_problem(fields["scope"], fields["scope_id"])
    if why:
        return _refuse(why)
    if b.get("id"):
        ev = Event.objects.filter(pk=_pk(b["id"])).first()
        if not ev:
            return _refuse("There is no such event.", 404)
        for k, v in fields.items():
            setattr(ev, k, v)
    else:
        ev = Event(created_by=_text(b, "by", "console")[:150], **fields)
    why = _model_problem(ev)
    if why:
        return _refuse(why)
    ev.save()
    if not ev.join_url and ev.kind != "other":  # a Jitsi room when no link was given
        # The random part keeps strangers out: a room name made only from the title could be guessed.
        ev.join_url = f"https://meet.jit.si/LIL-{ev.pk}-{slugify(ev.title)[:40]}-{secrets.token_hex(4)}"
        ev.save(update_fields=["join_url"])
    return JsonResponse({"ok": True, "id": ev.pk, "join_url": ev.join_url})


@csrf_exempt
@require_POST
def internal_console_event_cancel(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Event
    b = _json_or_empty(request.body)
    ev = Event.objects.filter(pk=_pk(b.get("id"))).first()
    if not ev:
        return _refuse("There is no such event.", 404)
    ev.cancelled_at = timezone.now()
    ev.save(update_fields=["cancelled_at"])
    return JsonResponse({"ok": True, "id": ev.pk})


@csrf_exempt
@require_POST
def internal_console_event_broadcast(request):
    if not _internal_ok(request):
        raise Http404
    from . import outbox
    from .models import Event
    b = _json_or_empty(request.body)
    ev = Event.objects.filter(pk=_pk(b.get("id"))).first()
    if not ev:
        return _refuse("There is no such event.", 404)
    if ev.cancelled:
        return _refuse("This event is cancelled.", 409)
    if ev.is_past:
        return _refuse("This event is over.", 409)
    recipients = _event_recipients(ev)
    when = timezone.localtime(ev.starts_at).strftime("%a %d %b %Y, %H:%M")
    body = (f"{ev.title}\n{when} Freetown time ({ev.duration_minutes} min)\n\n{ev.summary}\n\n"
            f"{'Join: ' + ev.join_url if ev.join_url else ''}\n\nLegas Institute of Learning")
    # Same event, same start time, same day: once for each learner. A reminder on another day still goes out.
    prefix = f"event:{ev.pk}:{ev.starts_at:%Y%m%d%H%M}:{timezone.now():%Y%m%d}"
    queued = outbox.queue(prefix, f"LIL {ev.get_kind_display()}: {ev.title}", body, recipients)
    return JsonResponse({"ok": True, "id": ev.pk, "recipients": len(recipients), "queued": queued})


# --- Console announcements: draft/list/broadcast (ADR 0004) ---
@require_GET
def internal_console_announcements(request):
    if not _internal_ok(request):
        raise Http404
    from . import outbox
    from .models import Announcement
    rows = [{"id": a.pk, "title": a.title, "scope": a.scope, "scope_id": a.scope_id, "status": a.status,
             "created_by": a.created_by, "created_at": a.created_at.isoformat(),
             "sent_at": a.sent_at.isoformat() if a.sent_at else None, "recipients": a.recipients,
             **(outbox.progress(f"announcement:{a.pk}") if a.status == "sent" else {})}
            for a in Announcement.objects.all()[:200]]
    return JsonResponse({"announcements": rows})


@csrf_exempt
@require_POST
def internal_console_announcement_save(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Announcement
    b = _json_or_empty(request.body)
    fields = dict(title=_text(b, "title"), body=_text(b, "body"), scope=_text(b, "scope", "all"), scope_id=_text(b, "scope_id"))
    if not fields["title"] or not fields["body"]:
        return _refuse("Give a title and a message.")
    why = _scope_problem(fields["scope"], fields["scope_id"])
    if why:
        return _refuse(why)
    if b.get("id"):
        a = Announcement.objects.filter(pk=_pk(b["id"])).first()
        if not a:
            return _refuse("There is no such announcement.", 404)
        if a.status == "sent":
            return _refuse("This announcement was sent, so it cannot be changed.", 409)
        for k, v in fields.items():
            setattr(a, k, v)
    else:
        a = Announcement(created_by=_text(b, "by", "console")[:150], **fields)
    why = _model_problem(a)
    if why:
        return _refuse(why)
    a.save()
    return JsonResponse({"ok": True, "id": a.pk})


@csrf_exempt
@require_POST
def internal_console_announcement_broadcast(request):
    if not _internal_ok(request):
        raise Http404
    from . import outbox
    from .models import Announcement
    b = _json_or_empty(request.body)
    with transaction.atomic():
        a = Announcement.objects.select_for_update().filter(pk=_pk(b.get("id"))).first()
        if not a:
            return _refuse("There is no such announcement.", 404)
        if a.status == "sent":
            return _refuse("This announcement was already sent.", 409)
        recipients = _scope_recipients(a.scope, a.scope_id)
        if not recipients:
            return _refuse("No learner matches this audience yet, so nothing was sent.", 409)
        queued = outbox.queue(f"announcement:{a.pk}", f"LIL: {a.title}", f"{a.body}\n\nLegas Institute of Learning", recipients)
        a.status, a.sent_at, a.recipients = "sent", timezone.now(), len(recipients)
        a.save(update_fields=["status", "sent_at", "recipients"])
    return JsonResponse({"ok": True, "id": a.pk, "recipients": len(recipients), "queued": queued})


# --- Console tutor management: profile, course/path assignment with a guide (ADR 0004) ---
@csrf_exempt
@require_POST
def internal_console_tutor_save(request):
    if not _internal_ok(request):
        raise Http404
    from django.contrib.auth import get_user_model
    from .models import Tutor
    b = _json_or_empty(request.body)
    U = get_user_model()
    name, email = _text(b, "name"), _text(b, "email").lower()
    if not name or not email:
        return _refuse("Give a name and an email.")
    try:
        validate_email(email)
    except ValidationError:
        return _refuse("Email: enter a valid email address.")
    fields = {k: _text(b, k) for k in ("headline", "bio", "contact") if k in b}  # a field that was not sent keeps its value
    fields.update(name=name, active=bool(b.get("active", True)))
    if b.get("id"):
        t = Tutor.objects.select_related("user").filter(pk=_pk(b["id"])).first()
        if not t:
            return _refuse("There is no such tutor.", 404)
        if t.user.email.lower() != email:
            return _refuse("The email is the tutor's sign-in, so it cannot be changed here. Add a new tutor for a new address.", 409)
    else:
        user = U.objects.filter(email__iexact=email).first() or U.objects.get_or_create(username=email, defaults={"email": email})[0]
        t = Tutor.objects.filter(user=user).first() or Tutor(user=user)
    for k, v in fields.items():
        setattr(t, k, v)
    why = _model_problem(t)
    if why:
        return _refuse(why)
    t.save()
    return JsonResponse({"ok": True, "id": t.pk})


@csrf_exempt
@require_POST
def internal_console_tutor_assign(request):
    if not _internal_ok(request):
        raise Http404
    from .models import Tutor, TutorAssignment
    b = _json_or_empty(request.body)
    t = Tutor.objects.filter(pk=_pk(b.get("tutor_id"))).first()
    scope, scope_id = _text(b, "scope"), _text(b, "scope_id")
    if not t:
        return _refuse("There is no such tutor.", 404)
    if scope not in ("course", "path"):
        return _refuse("Pick a course or a path.")
    why = _scope_problem(scope, scope_id)
    if why:
        return _refuse(why)
    a = TutorAssignment.objects.filter(tutor=t, scope=scope, scope_id=scope_id).first() or TutorAssignment(tutor=t, scope=scope, scope_id=scope_id)
    a.guide_kind, a.guide_url = _text(b, "guide_kind"), _text(b, "guide_url")
    if bool(a.guide_kind) != bool(a.guide_url):
        return _refuse("Give both the kind of guide and its link, or neither.")
    why = _model_problem(a)
    if why:
        return _refuse(why)
    a.save()
    return JsonResponse({"ok": True, "id": a.pk})


@csrf_exempt
@require_POST
def internal_console_tutor_unassign(request):
    if not _internal_ok(request):
        raise Http404
    from .models import TutorAssignment
    b = _json_or_empty(request.body)
    n, _ = TutorAssignment.objects.filter(pk=_pk(b.get("assignment_id"))).delete()
    return JsonResponse({"ok": True}) if n else _refuse("This assignment was already removed.", 404)


# --- Console analytics: aggregate learning-system figures (ADR 0004) ---
@require_GET
def internal_console_analytics(request):
    if not _internal_ok(request):
        raise Http404
    from django.db.models import Count
    from django.db.models.functions import TruncMonth
    from .models import Certificate, Cohort, CohortMembership, Enrolment, PathEnrolment

    by_course = {}
    for row in Enrolment.objects.values("course_id").annotate(
            enrolled=Count("id"), done=Count("completed_at")):
        by_course[row["course_id"]] = {"course": row["course_id"], "enrolled": row["enrolled"],
                                       "complete": row["done"]}
    courses = sorted(by_course.values(), key=lambda r: -r["enrolled"])

    paths = [{"path": r["path_id"], "learners": r["n"]}
             for r in PathEnrolment.objects.values("path_id").annotate(n=Count("id")).order_by("-n")]

    cohorts = []
    for c in Cohort.objects.all():
        members = CohortMembership.objects.filter(cohort=c).count()
        cohorts.append({"name": c.name, "members": members, "active": c.active})

    signups = [{"month": r["m"].strftime("%Y-%m"), "n": r["n"]}
               for r in Student.objects.filter(onboarded_at__isnull=False)
               .annotate(m=TruncMonth("onboarded_at")).values("m").annotate(n=Count("id")).order_by("m")]

    return JsonResponse({
        "totals": {
            "learners": Student.objects.count(),
            "onboarded": Student.objects.filter(onboarded_at__isnull=False).count(),
            "enrolments": Enrolment.objects.count(),
            "completions": Enrolment.objects.filter(completed_at__isnull=False).count(),
            "certificates": Certificate.objects.filter(revoked_at__isnull=True).count(),
        },
        "by_course": courses, "by_path": paths, "cohorts": cohorts, "signups": signups,
    })


# --- Handed-in work: Moodle reports it, a tutor marks it in the Console, the mark goes back to Moodle (ADR 0004) ---
WORK_FILE_LIMIT = 11 * 1024 * 1024


def _tell_learner(sub):
    """One email for each decision."""
    from . import outbox
    name, passed = sub.title.removeprefix("Task: ") or sub.module_id, sub.status == "passed"
    course = (catalogue.by_id(sub.course_id) or {}).get("title", sub.course_id)
    body = (f"Hello {sub.student.display_name},\n\n"
            + (f"Your work for \"{name}\" ({course}) passed.\n" if passed else
               f"Your work for \"{name}\" ({course}) needs some more work before it passes. You can improve it and hand it in again.\n")
            + (f"\nWhat your tutor wrote:\n\n{sub.grade_notes}\n" if sub.grade_notes else "")
            + f"\nOpen the course: {settings.PORTAL_URL}/courses/{sub.course_id}/\n\nLegas Institute of Learning")
    outbox.queue(f"work:{sub.pk}:{sub.status}", f"LIL: {'Passed' if passed else 'More work needed'}: {name}", body, [sub.student.user.email])


@csrf_exempt
@require_POST
def internal_work(request):
    """Moodle reports one attempt at an evidence task: handed in, changed, or marked in Moodle itself."""
    if not _internal_ok(request):
        raise Http404
    from .models import TaskSubmission
    b = _json_or_empty(request.body)
    moodle_id = _pk(b.get("submission"))
    if not moodle_id or not _text(b, "task"):
        return _refuse("submission and task are required")
    s = Student.objects.filter(user__email__iexact=_text(b, "email")).first()
    if not s:
        return JsonResponse({"ok": True, "known": False})  # not a learner here (an administrator trying a task)
    try:
        at = datetime.fromtimestamp(int(b.get("at") or 0), tz=dt_timezone.utc) if b.get("at") else timezone.now()
    except (TypeError, ValueError, OverflowError, OSError):
        at = timezone.now()
    files = [{"id": _pk(f.get("id")), "name": str(f.get("name") or "file")[:255], "size": _pk(f.get("size"))}
             for f in (b.get("files") if isinstance(b.get("files"), list) else [])[:20] if isinstance(f, dict)]
    result, feedback = _text(b, "result"), _text(b, "feedback")
    with transaction.atomic():
        sub = TaskSubmission.objects.select_for_update().filter(moodle_id=moodle_id).first() or TaskSubmission(moodle_id=moodle_id)
        sub.student, sub.course_id, sub.module_id = s, _text(b, "course")[:60], _text(b, "task")[:160]
        sub.title, sub.attempt = _text(b, "title")[:255], min(max(_pk(b.get("attempt")), 1), 30000)
        sub.notes, sub.files, sub.submitted_at = _text(b, "text")[:50000], files, at
        marked_here = sub.status == result
        if result in ("passed", "revise") and not marked_here:
            sub.status, sub.grade_notes, sub.graded_by, sub.graded_at = result, feedback, "Moodle", timezone.now()
        sub.save()
    if result in ("passed", "revise") and not marked_here:
        _tell_learner(sub)
    return JsonResponse({"ok": True, "known": True, "id": sub.pk, "status": sub.status})


def _work_row(sub):
    return {"id": sub.pk, "student": sub.student.display_name, "student_number": sub.student.student_number,
            "course": sub.course_id, "course_title": (catalogue.by_id(sub.course_id) or {}).get("title", sub.course_id),
            "module": sub.module_id, "title": sub.title.removeprefix("Task: ") or sub.module_id, "attempt": sub.attempt,
            "files": len(sub.files), "status": sub.status, "graded_by": sub.graded_by, "submitted_at": sub.submitted_at.isoformat(),
            "graded_at": sub.graded_at.isoformat() if sub.graded_at else None}


@require_GET
def internal_console_submissions(request):
    """The list a tutor works through: what waits longest comes first; marked work, newest first."""
    if not _internal_ok(request):
        raise Http404
    from .models import TaskSubmission
    qs = TaskSubmission.objects.select_related("student", "student__user")
    status, courses = request.GET.get("status"), [c for c in (request.GET.get("courses") or "").split(",") if c]
    if status:
        qs = qs.filter(status=status)
    if courses:
        qs = qs.filter(course_id__in=courses)
    qs = qs.order_by("submitted_at" if status == "submitted" else "-submitted_at", "pk")
    limit, offset = _int_param(request, "limit", 50, lo=1, hi=200), _int_param(request, "offset", 0)
    return JsonResponse({"total": qs.count(), "submissions": [_work_row(s) for s in qs[offset:offset + limit]]})


def _submission_or_404(request):
    from .models import TaskSubmission
    return get_object_or_404(TaskSubmission.objects.select_related("student", "student__user"), pk=_pk(request.GET.get("id")))


@require_GET
def internal_console_submission(request):
    if not _internal_ok(request):
        raise Http404
    from .models import TaskSubmission
    sub = _submission_or_404(request)
    earlier = TaskSubmission.objects.filter(student=sub.student, module_id=sub.module_id).exclude(pk=sub.pk).order_by("-attempt")
    return JsonResponse({**_work_row(sub), "text": sub.notes, "files": sub.files, "feedback": sub.grade_notes,
                         "work": catalogue.work(sub.module_id),
                         "others": [{**_work_row(o), "feedback": o.grade_notes} for o in earlier[:10]]})


@require_GET
def internal_console_submission_file(request):
    if not _internal_ok(request):
        raise Http404
    from . import moodle
    sub, fid = _submission_or_404(request), _pk(request.GET.get("file"))
    f = next((f for f in sub.files if f["id"] == fid), None)
    if not f or not sub.moodle_id:
        raise Http404
    try:
        data = moodle.work_file(sub.moodle_id, fid, WORK_FILE_LIMIT)
    except moodle.WorkRefused as exc:
        return _refuse(exc, 409)
    return HttpResponse(data, content_type="application/octet-stream")


@csrf_exempt
@require_POST
def internal_console_submission_grade(request):
    if not _internal_ok(request):
        raise Http404
    from . import moodle
    from .models import TaskSubmission
    b = _json_or_empty(request.body)
    result, feedback = b.get("result"), _text(b, "notes")[:10000]
    if result not in ("passed", "revise"):
        return _refuse("Pick Pass or More work needed.")
    if result == "revise" and not feedback:
        return _refuse("Write what the learner should improve.")
    with transaction.atomic():
        s = TaskSubmission.objects.select_for_update().filter(pk=_pk(b.get("id"))).first()
        if not s:
            return _refuse("There is no such work.", 404)
        if s.status != "submitted":
            return _refuse(f"This work was already marked by {s.graded_by or 'someone else'}.", 409)
        if s.moodle_id:
            try:
                moodle.grade_work(s.moodle_id, result, feedback)
            except moodle.WorkRefused as exc:
                return _refuse(exc, 409)
        s.status, s.grade_notes, s.graded_by, s.graded_at = result, feedback, _text(b, "by", "console")[:254], timezone.now()
        s.save(update_fields=["status", "grade_notes", "graded_by", "graded_at"])
    AuditEvent.objects.create(actor=s.graded_by[:150], action=f"task_{result}", student=s.student)
    _tell_learner(s)
    return JsonResponse({"ok": True, "id": s.pk, "status": s.status})
