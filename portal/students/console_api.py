"""What the Console may read and do on the learning system (ADR 0004), beside the endpoints in views.py.

Every view needs the shared key and is never answered through the public address (`_internal_ok`). A refusal carries
a reason in plain words, because the Console shows it to the person who pressed the button.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.db.models import Avg, Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from . import catalogue, certificates, moodle, outbox, vault
from .models import (AccountRemoval, AuditEvent, Certificate, Cohort, CohortMembership, Document, Enrolment, Event, HelpThread, OutboxEmail,
                     PathEnrolment, Student, TaskSubmission, Tutor)
from .views import _int_param, _internal_ok, _json_or_empty, _model_problem, _pk, _refuse, _text


def internal(method):
    def deco(view):
        @csrf_exempt
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not _internal_ok(request) or request.method != method:
                raise Http404
            return view(request, *args, **kwargs)
        return wrapped
    return deco


def _csv(request, name):
    return [x for x in (request.GET.get(name) or "").split(",") if x]


def _course_title(cid):
    return (catalogue.by_id(cid) or {}).get("title", cid)


def _log(by, action, student=None, detail=""):
    AuditEvent.objects.create(actor=(by or "console")[:150], action=action[:40], student=student, detail=detail[:300])


def _day(value):
    """A date from a form: None when empty, False when it is not a date."""
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return False


# ---------- figures ----------
def _covered(courses):
    """The learners of these courses, or everyone when the viewer is not limited."""
    return Student.objects.filter(pk__in=Enrolment.objects.filter(course_id__in=courses).values("student_id")) if courses else Student.objects.all()


@internal("GET")
def overview(request):
    courses = _csv(request, "courses")
    learners = _covered(courses)
    enrol, work, helps = Enrolment.objects.all(), TaskSubmission.objects.filter(status="submitted"), HelpThread.objects.filter(status="open")
    if courses:
        enrol, work, helps = enrol.filter(course_id__in=courses), work.filter(course_id__in=courses), helps.filter(course_id__in=courses)
    oldest = work.order_by("submitted_at").first()
    certs = Certificate.objects.filter(revoked_at__isnull=True)
    now = timezone.now()
    return JsonResponse({
        "learners": learners.count(), "onboarded": learners.filter(onboarded_at__isnull=False).count(),
        "enrolments": enrol.count(), "completions": enrol.filter(completed_at__isnull=False).count(),
        "certificates": (certs.filter(subject_type="course", subject_id__in=courses) if courses else certs).count(),
        "cohorts": Cohort.objects.filter(active=True).count(), "tutors": Tutor.objects.filter(active=True).count(),
        "events_upcoming": Event.objects.filter(starts_at__gte=now, cancelled_at__isnull=True).count(),
        "to_mark": work.count(), "oldest_work": oldest.submitted_at.isoformat() if oldest else None,
        "help_open": helps.count(),
        "documents_waiting": Document.objects.filter(verified=False, student__in=learners).count(),
        "removals": Student.objects.filter(deletion_requested_at__isnull=False).count(),
        "active_week": enrol.filter(last_opened_at__gte=now - timedelta(days=7)).values("student_id").distinct().count(),
        "emails_waiting": OutboxEmail.objects.filter(sent_at__isnull=True, attempts__lt=outbox.MAX_ATTEMPTS).count(),
    })


def _months(qs, field):
    from django.db.models.functions import TruncMonth
    return [{"month": r["m"].strftime("%Y-%m"), "n": r["n"]}
            for r in qs.filter(**{field + "__isnull": False}).annotate(m=TruncMonth(field)).values("m").annotate(n=Count("id")).order_by("m")]


@internal("GET")
def analytics(request):
    courses = _csv(request, "courses")
    enrol, learners, work = Enrolment.objects.all(), _covered(courses), TaskSubmission.objects.all()
    if courses:
        enrol, work = enrol.filter(course_id__in=courses), work.filter(course_id__in=courses)
    marked = [(s.graded_at - s.submitted_at).total_seconds() / 86400
              for s in work.filter(graded_at__isnull=False).only("graded_at", "submitted_at").order_by("-graded_at")[:500]]
    certs = Certificate.objects.filter(revoked_at__isnull=True)
    if courses:
        certs = certs.filter(subject_type="course", subject_id__in=courses)
    week = timezone.now() - timedelta(days=7)
    return JsonResponse({
        "totals": {"learners": learners.count(), "onboarded": learners.filter(onboarded_at__isnull=False).count(),
                   "enrolments": enrol.count(), "completions": enrol.filter(completed_at__isnull=False).count(), "certificates": certs.count(),
                   "active_week": enrol.filter(last_opened_at__gte=week).values("student_id").distinct().count()},
        "marking": {"waiting": work.filter(status="submitted").count(), "passed": work.filter(status="passed").count(),
                    "revise": work.filter(status="revise").count(), "days_to_mark": round(sum(marked) / len(marked), 1) if marked else None},
        "by_course": [{"course": r["course_id"], "title": _course_title(r["course_id"]), "enrolled": r["enrolled"], "complete": r["done"],
                       "average": round(r["avg"] or 0)}
                      for r in enrol.values("course_id").annotate(enrolled=Count("id"), done=Count("completed_at"), avg=Avg("percent")).order_by("-enrolled")],
        "by_path": [] if courses else [{"path": r["path_id"], "title": (catalogue.path_by_id(r["path_id"]) or {}).get("title", r["path_id"]), "learners": r["n"]}
                                       for r in PathEnrolment.objects.values("path_id").annotate(n=Count("id")).order_by("-n")],
        "cohorts": [] if courses else [{"name": c.name, "members": c.n, "active": c.active} for c in Cohort.objects.annotate(n=Count("memberships"))],
        "signups": _months(learners, "onboarded_at"),
        "by_country": [] if courses else [{"country": r["country"] or "Not given", "n": r["n"]}
                                          for r in learners.filter(onboarded_at__isnull=False).values("country").annotate(n=Count("id")).order_by("-n")[:15]],
    })


@internal("GET")
def totals(request):
    """A partner's figures: totals for its cohorts and never a name. Groups below `min` learners are not broken down,
    because a total for two people says something about each of them."""
    ids = [_pk(x) for x in _csv(request, "cohorts")]
    least = _int_param(request, "min", 5, lo=1, hi=100)
    out, everyone, hidden = [], set(), False
    for c in Cohort.objects.filter(pk__in=ids):
        members = list(c.memberships.values_list("student_id", flat=True))
        if len(members) >= least:
            everyone |= set(members)
        elif members:  # left out of the sum too: the difference would give the small group away
            hidden = True
        out.append({"name": c.name, "active": c.active, "starts_on": c.starts_on.isoformat() if c.starts_on else None, **_group(members, least)})
    return JsonResponse({"cohorts": out, "all": {"learners": None, "hidden": True} if hidden and not everyone else _group(list(everyone), least),
                         "some_hidden": hidden, "min": least})


def _group(students, least):
    if len(students) < least:
        return {"learners": len(students) if not students else None, "hidden": bool(students)}
    e = Enrolment.objects.filter(student_id__in=students)
    week = timezone.now() - timedelta(days=7)
    return {"learners": len(students), "hidden": False, "enrolments": e.count(), "completions": e.filter(completed_at__isnull=False).count(),
            "average": round(e.aggregate(a=Avg("percent"))["a"] or 0),
            "certificates": Certificate.objects.filter(student_id__in=students, revoked_at__isnull=True).count(),
            "active_week": e.filter(last_opened_at__gte=week).values("student_id").distinct().count()}


@internal("GET")
def titles(request):
    """Course names, so that the Console never shows a bare id."""
    return JsonResponse({"courses": {c["id"]: c["title"] for c in catalogue.courses()}})


# ---------- cohorts ----------
def _cohort_row(c):
    return {"id": c.pk, "name": c.name, "path_id": c.path_id, "summary": c.summary, "members": c.member_count, "active": c.active,
            "starts_on": c.starts_on.isoformat() if c.starts_on else None, "ends_on": c.ends_on.isoformat() if c.ends_on else None}


@internal("GET")
def cohort(request):
    c = Cohort.objects.filter(pk=_pk(request.GET.get("id"))).first()
    if not c:
        raise Http404
    rows = []
    for m in c.memberships.select_related("student", "student__user").annotate(avg=Avg("student__enrolments__percent"), done=Count("student__enrolments__completed_at")):
        rows.append({"number": m.student.student_number, "name": m.student.display_name, "email": m.student.user.email,
                     "average": round(m.avg or 0), "complete": m.done, "joined": m.joined_at.date().isoformat()})
    return JsonResponse({**_cohort_row(c), "people": rows})


@internal("POST")
def cohort_save(request):
    b = _json_or_empty(request.body)
    starts, ends = _day(_text(b, "starts_on")), _day(_text(b, "ends_on"))
    if not _text(b, "name"):
        return _refuse("Give the cohort a name.")
    if starts is False or ends is False:
        return _refuse("Give the dates as day, month and year.")
    if starts and ends and ends < starts:
        return _refuse("The end date is before the start date.")
    if _text(b, "path_id") and not catalogue.path_by_id(_text(b, "path_id")):
        return _refuse(f"There is no path with the id '{_text(b, 'path_id')}'.")
    c = Cohort.objects.filter(pk=_pk(b.get("id"))).first() if b.get("id") else Cohort()
    if not c:
        return _refuse("There is no such cohort.", 404)
    c.name, c.path_id, c.summary = _text(b, "name"), _text(b, "path_id"), _text(b, "summary")
    c.starts_on, c.ends_on, c.active = starts, ends, bool(b.get("active", True))
    why = _model_problem(c)
    if why:
        return _refuse(why)
    c.save()
    _log(_text(b, "by"), "cohort_saved", detail=f"{c.pk} {c.name}")
    return JsonResponse({"ok": True, "id": c.pk})


@internal("POST")
def cohort_members(request):
    """Add learners by student number or email, or remove one. Unknown entries come back by name, never silently lost."""
    b = _json_or_empty(request.body)
    c = Cohort.objects.filter(pk=_pk(b.get("id"))).first()
    if not c:
        return _refuse("There is no such cohort.", 404)
    unknown, added, removed = [], 0, 0
    for who in [str(x).strip() for x in (b.get("add") if isinstance(b.get("add"), list) else [])][:500]:
        if not who:
            continue
        s = Student.objects.filter(Q(student_number__iexact=who) | Q(user__email__iexact=who)).first()
        if not s:
            unknown.append(who[:120])
            continue
        added += CohortMembership.objects.get_or_create(cohort=c, student=s)[1]
    if b.get("remove"):
        removed = CohortMembership.objects.filter(cohort=c, student__student_number=_text(b, "remove")).delete()[0]
    _log(_text(b, "by"), "cohort_members", detail=f"{c.pk} added {added} removed {removed}")
    return JsonResponse({"ok": True, "added": added, "removed": removed, "unknown": unknown})


# ---------- help questions ----------
def _thread_row(t):
    return {"id": t.pk, "subject": t.subject, "course": t.course_id, "course_title": _course_title(t.course_id) if t.course_id else "",
            "student": t.student.display_name, "student_number": t.student.student_number, "status": t.status,
            "created": t.created_at.isoformat(), "updated": t.updated_at.isoformat()}


@internal("GET")
def help_threads(request):
    qs = HelpThread.objects.select_related("student", "student__user")
    status, courses = request.GET.get("status"), _csv(request, "courses")
    if status in ("open", "answered", "closed"):
        qs = qs.filter(status=status)
    if courses:
        qs = qs.filter(course_id__in=courses)
    qs = qs.order_by("updated_at" if status == "open" else "-updated_at")
    limit, offset = _int_param(request, "limit", 50, lo=1, hi=200), _int_param(request, "offset", 0)
    return JsonResponse({"total": qs.count(), "threads": [_thread_row(t) for t in qs[offset:offset + limit]]})


@internal("GET")
def help_thread(request):
    t = HelpThread.objects.select_related("student", "student__user").filter(pk=_pk(request.GET.get("id"))).first()
    if not t:
        raise Http404
    return JsonResponse({**_thread_row(t), "replies": [
        {"name": r.author_name or r.author_email, "staff": r.from_staff, "body": r.body, "at": r.created_at.isoformat()} for r in t.replies.all()]})


@internal("POST")
def help_reply(request):
    b = _json_or_empty(request.body)
    body, close = _text(b, "body")[:10000], bool(b.get("close"))
    with transaction.atomic():
        t = HelpThread.objects.select_for_update().filter(pk=_pk(b.get("id"))).first()
        if not t:
            return _refuse("There is no such question.", 404)
        if not body and not close:
            return _refuse("Write an answer.")
        if body:
            r = t.replies.create(author_email=_text(b, "by")[:254], author_name=_text(b, "name")[:160], from_staff=True, body=body)
        t.status = "closed" if close else "answered"
        t.save(update_fields=["status", "updated_at"])
    if body:
        outbox.queue(f"help:{r.pk}", f"LIL: an answer to your question: {t.subject}",
                     f"Hello {t.student.display_name},\n\n{r.author_name or 'A tutor'} answered your question \"{t.subject}\":\n\n{body}\n\n"
                     f"Read it or reply here: {settings.PORTAL_URL}/help/{t.pk}/\n\nLegas Institute of Learning", [t.student.user.email])
    _log(_text(b, "by"), "help_reply", t.student, f"{t.pk} {'closed' if close else 'answered'}")
    return JsonResponse({"ok": True, "status": t.status})


# ---------- learners' documents ----------
def _doc_row(d):
    return {"id": d.pk, "kind": d.get_kind_display(), "title": d.title, "issuer": d.issuer, "year": d.year, "size": d.size,
            "student": d.student.full_name or d.student.display_name, "student_number": d.student.student_number, "uploaded": d.uploaded_at.isoformat(),
            "verified": d.verified, "verified_by": d.verified_by, "courses": list(d.student.enrolments.values_list("course_id", flat=True)),
            "file": f"{d.student.student_number}-{d.pk}{vault.ALLOWED.get(d.content_type, '')}"}


@internal("GET")
def documents(request):
    qs = Document.objects.select_related("student", "student__user")
    if request.GET.get("status") == "waiting":
        qs = qs.filter(verified=False).order_by("uploaded_at")
    if request.GET.get("number"):
        qs = qs.filter(student__student_number=request.GET["number"])
    courses = _csv(request, "courses")
    if courses:
        qs = qs.filter(student__in=_covered(courses))
    limit, offset = _int_param(request, "limit", 50, lo=1, hi=200), _int_param(request, "offset", 0)
    return JsonResponse({"total": qs.count(), "documents": [_doc_row(d) for d in qs[offset:offset + limit]]})


def _doc(value):
    return Document.objects.select_related("student", "student__user").filter(pk=_pk(value)).first()


@internal("GET")
def document(request):
    d = _doc(request.GET.get("id"))
    if not d:
        raise Http404
    return JsonResponse(_doc_row(d))


@internal("GET")
def document_file(request):
    d = _doc(request.GET.get("id"))
    if not d:
        raise Http404
    try:
        data = vault.load(d.stored_name)
    except Exception:  # noqa: BLE001 - a missing or damaged file is told, not hidden behind a server error
        return _refuse("The stored file cannot be opened.", 409)
    _log(request.GET.get("by"), "document_viewed_by_staff", d.student, f"{d.pk} {d.kind}")
    return HttpResponse(data, content_type="application/octet-stream")


@internal("POST")
def document_verify(request):
    b = _json_or_empty(request.body)
    d, on = _doc(b.get("id")), bool(b.get("verified"))
    if not d:
        return _refuse("There is no such document.", 404)
    d.verified, d.verified_by, d.verified_at = on, _text(b, "by")[:150] if on else "", timezone.now() if on else None
    d.save(update_fields=["verified", "verified_by", "verified_at"])
    _log(_text(b, "by"), "document_verified" if on else "document_unverified", d.student, f"{d.pk} {d.kind}")
    return JsonResponse({"ok": True, "verified": on})


# ---------- certificates and courses of one learner ----------
@internal("POST")
def certificate(request):
    b = _json_or_empty(request.body)
    c, revoke, reason = Certificate.objects.filter(code=_text(b, "code").upper()).first(), bool(b.get("revoke")), _text(b, "reason")[:200]
    if not c:
        return _refuse("There is no such certificate.", 404)
    if revoke and not reason:
        return _refuse("Give the reason. Anyone who checks the certificate sees it.")
    c.revoked_at, c.revoked_reason, c.revoked_by = (timezone.now(), reason, _text(b, "by")[:150]) if revoke else (None, "", "")
    c.save(update_fields=["revoked_at", "revoked_reason", "revoked_by"])
    _log(_text(b, "by"), "certificate_revoked" if revoke else "certificate_unrevoked", c.student, f"{c.kind}:{c.code}")
    return JsonResponse({"ok": True, "valid": c.valid})


@internal("POST")
def learner_course(request):
    """Give a learner a course, or take it away, on Moodle and here in one step. Staff use this to pass the usual order of courses."""
    b = _json_or_empty(request.body)
    s = Student.objects.select_related("user").filter(student_number=_text(b, "number")).first()
    course, on = _text(b, "course"), bool(b.get("on"))
    if not s:
        return _refuse("There is no such learner.", 404)
    if not catalogue.by_id(course):
        return _refuse(f"There is no course with the id '{course}'.")
    try:
        moodle.act("enrol" if on else "unenrol", email=s.user.email, course=course)
    except moodle.WorkRefused as exc:
        return _refuse(exc, 409)
    if on:
        Enrolment.objects.get_or_create(student=s, course_id=course)
    else:
        Enrolment.objects.filter(student=s, course_id=course, completed_at__isnull=True).delete()
    _log(_text(b, "by"), "course_given" if on else "course_removed", s, course)
    return JsonResponse({"ok": True})


# ---------- account removal ----------
@internal("GET")
def removals(request):
    rows = [{"number": s.student_number, "name": s.full_name or s.display_name, "email": s.user.email, "asked": s.deletion_requested_at.isoformat(),
             "due": (s.deletion_requested_at + timedelta(days=30)).date().isoformat(), "certificates": s.certificates.count()}
            for s in Student.objects.filter(deletion_requested_at__isnull=False).select_related("user").order_by("deletion_requested_at")]
    return JsonResponse({"requests": rows, "signin_waiting": AccountRemoval.objects.filter(done_at__isnull=True).count()})


@internal("POST")
def learner_remove(request):
    """Carry out a learner's own request: Moodle first (it can refuse), then files, then the record. Certificates stay
    valid without the account, as the privacy notice says. The sign-in account goes next, by `lil-forget-accounts`."""
    b = _json_or_empty(request.body)
    s = Student.objects.select_related("user").filter(student_number=_text(b, "number")).first()
    if not s:
        return _refuse("There is no such learner.", 404)
    if not s.deletion_requested_at:
        return _refuse("This learner has not asked for deletion.", 409)
    if b.get("keep"):  # the learner changed their mind
        s.deletion_requested_at = None
        s.save(update_fields=["deletion_requested_at"])
        _log(_text(b, "by"), "deletion_withdrawn", s)
        return JsonResponse({"ok": True, "kept": True})
    if s.user.is_staff or s.user.is_superuser:
        return _refuse("This is a staff account. Remove the staff rights first.", 409)
    email = s.user.email
    try:
        moodle.act("forget", email=email)
    except moodle.WorkRefused as exc:
        return _refuse(exc, 409)
    for d in s.documents.all():
        vault.delete(d.stored_name)
    with transaction.atomic():
        for c in s.certificates.all():
            c.recipient_identity, c.student = certificates.recipient_identity(c), None
            c.save(update_fields=["recipient_identity", "student"])
        OutboxEmail.objects.filter(to__iexact=email).delete()
        AccountRemoval.objects.create(email=email)
        _log(_text(b, "by"), "learner_removed", detail=s.student_number)
        s.user.delete()
    return JsonResponse({"ok": True})
