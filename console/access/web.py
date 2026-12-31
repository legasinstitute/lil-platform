"""Small things that every page module needs."""
import csv
from datetime import date, datetime
from datetime import time as clock

from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect
from django.utils import timezone

from . import academics, audit, perms, portal_client


def ip(request):
    # Cloudflare sets CF-Connecting-IP itself. The first X-Forwarded-For entry can be written by the visitor, so it is not used.
    return request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get("REMOTE_ADDR")


def log(request, action, target="", detail=None):
    audit.record(request.person.email, action, target, detail or {}, ip(request))


def login_required_person(view):
    def wrapped(request, *args, **kwargs):
        if request.person is None:
            return redirect("login")
        return view(request, *args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped


def field(request, name, limit=5000):
    return (request.POST.get(name) or "").strip()[:limit]


def page_number(request) -> int:
    v = request.GET.get("page", "")
    return max(1, int(v)) if v.isascii() and v.isdigit() and len(v) < 6 else 1


def day(value: str):
    """A date from a form. None when empty; ValueError when it is not a date."""
    return date.fromisoformat(value) if value else None


def end_of(d):
    """The whole of the last day counts."""
    return timezone.make_aware(datetime.combine(d, clock.max)) if d else None


def csv_file(name: str, head: list, rows) -> HttpResponse:
    """A download that opens in Excel. A cell that starts like a formula gets a mark in front, so that Excel does not run it."""
    def safe(v):
        v = "" if v is None else str(v)
        return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v
    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="{name}-{timezone.localdate()}.csv"'
    resp.write("\ufeff")
    w = csv.writer(resp)
    w.writerow(head)
    w.writerows([safe(c) for c in r] for r in rows)
    return resp


def attachment(data: bytes, name: str) -> HttpResponse:
    """A file somebody uploaded: always a download, never shown inside the Console."""
    from django.utils.http import content_disposition_header
    resp = HttpResponse(data, content_type="application/octet-stream")
    resp["Content-Disposition"] = content_disposition_header(True, name)
    resp["Content-Security-Policy"] = "default-src 'none'; sandbox"
    return resp


# ---------- names of courses and paths ----------
def course_titles() -> dict:
    titles = cache.get("course_titles")
    if titles is None:
        try:
            titles = portal_client.get("titles").get("courses", {})
            cache.set("course_titles", titles, 600)
        except portal_client.PortalUnavailable:
            titles = {}
            cache.set("course_titles", titles, 20)
    return titles


def course_name(cid: str) -> str:
    return course_titles().get(cid) or cid.replace("-", " ").capitalize()


def course_list():
    return sorted(((c, course_name(c)) for c in academics.courses()), key=lambda x: x[1])


def path_list():
    return [(p["id"], p["title"]) for p in academics.all_paths() if p.get("status") == "open"]


def scope_name(scope: str, sid: str, cohorts: dict | None = None) -> str:
    if scope == "all" or not scope:
        return "All learners"
    if scope == "path":
        return "Path: " + (academics.path_by_id(sid) or {}).get("title", sid)
    if scope == "course":
        return "Course: " + course_name(sid)
    return "Cohort: " + (cohorts or {}).get(str(sid), str(sid))


def cohort_names() -> dict:
    try:
        return {str(c["id"]): c["name"] for c in portal_client.cohorts().get("cohorts", [])}
    except portal_client.PortalUnavailable:
        return {}


def audiences(person, perm: str):
    """The audiences this person may use `perm` for, as groups for one select field."""
    allowed, paths = perms.courses_for(person, perm), perms.paths_for(person, perm)
    groups = [] if allowed is not None else [("Everyone", [("all:", "All learners")])]
    groups += [("Paths", [(f"path:{i}", t) for i, t in path_list() if allowed is None or i in paths]),
               ("Courses", [(f"course:{i}", t) for i, t in course_list() if allowed is None or i in allowed])]
    if allowed is None:
        groups.append(("Cohorts", [(f"cohort:{i}", n) for i, n in cohort_names().items()]))
    return [g for g in groups if g[1]]


def reach(person, perm) -> dict:
    """The `courses` filter for the learning system. None when this person reaches nobody."""
    allowed = perms.courses_for(person, perm)
    if allowed is None:
        return {}
    return {"courses": ",".join(sorted(allowed))} if allowed else None
