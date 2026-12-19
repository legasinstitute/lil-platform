import hmac
import json
import logging
from urllib.parse import quote, urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import catalogue, vault
from .forms import DocumentForm, OnboardingForm, ProfileForm
from .models import AuditEvent, Document, Enrolment, Student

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


@require_POST
def logout_view(request):
    id_token = request.session.get("oidc_id_token")
    logout(request)
    params = {"post_logout_redirect_uri": settings.PORTAL_URL + "/"}
    if id_token:
        params["id_token_hint"] = id_token
    return redirect(f"{settings.OIDC_OP_LOGOUT_ENDPOINT}?{urlencode(params)}")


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
        then = request.session.pop("after_onboarding", None)
        if then and catalogue.by_id(then):
            Enrolment.objects.update_or_create(student=s, course_id=then)
            return redirect(learn_link(then))
        return redirect("dashboard")
    return render(request, "students/onboarding.html", {"form": form})


@onboarded_required
def dashboard(request):
    s = request.student
    enrolled = list(s.enrolments.all())
    ids = [e.course_id for e in enrolled]
    has_docs = s.documents.exists()
    return render(request, "students/dashboard.html", {
        "s": s,
        "enrolled": [(e, catalogue.by_id(e.course_id)) for e in enrolled if catalogue.by_id(e.course_id)],
        "recommended": catalogue.recommend(s, ids, has_docs),
        "doc_count": s.documents.count(),
    })


@onboarded_required
def courses(request):
    ids = set(request.student.enrolments.values_list("course_id", flat=True))
    return render(request, "students/courses.html", {"courses": catalogue.courses(), "started": ids})


def learn_link(course_id):
    return f"{settings.LEARN_URL}/lil/start.php?wantsurl=" + quote(f"/lil/enrol.php?course={course_id}", safe="")


@require_POST
@onboarded_required
def start_course(request, course_id):
    if not catalogue.by_id(course_id):
        raise Http404
    Enrolment.objects.update_or_create(student=request.student, course_id=course_id)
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
    Enrolment.objects.update_or_create(student=s, course_id=course_id)
    return redirect(learn_link(course_id))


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
        "courses": [{"course": e.course_id, "started": e.started_at.isoformat()} for e in s.enrolments.all()],
        "documents": [{"kind": d.kind, "title": d.title, "issuer": d.issuer, "year": d.year, "file": d.original_name,
                       "uploaded": d.uploaded_at.isoformat(), "verified": d.verified} for d in s.documents.all()],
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
    key = request.headers.get("X-LIL-Key", "")
    if "HTTP_CF_CONNECTING_IP" in request.META or not hmac.compare_digest(key, settings.INTERNAL_KEY):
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


def healthz(request):
    return HttpResponse("ok", content_type="text/plain")


def privacy(request):
    return render(request, "students/privacy.html")


def terms(request):
    return render(request, "students/terms.html")
