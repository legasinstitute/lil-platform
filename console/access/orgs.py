"""Vendors and partners: the staff side, and the area that the organisation's own people see (and nothing else)."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from . import mailer, options, perms, portal_client, web
from .models import Contract, Organisation, OrgFile, OrgTask

FILE_LIMIT = 10 * 1024 * 1024
FILE_TYPES = {".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".txt", ".png", ".jpg", ".jpeg", ".zip"}
AREAS = {"vendor": ("suppliers", "vendors", "Vendors", "vendor"), "partner": ("partners", "partners", "Partners", "partner")}


def for_kind(action):
    """The same pages serve vendors and partners; each kind has its own permission."""
    def deco(view):
        views = {k: perms.require(f"{area[0]}.{action}")(view) for k, area in AREAS.items()}

        @wraps(view)
        def wrapped(request, *args, kind, **kwargs):
            return views[kind](request, *args, kind=kind, **kwargs)
        return wrapped
    return deco


def _words(kind):
    area, url, many, one = AREAS[kind]
    return {"kind": kind, "list_url": url, "many": many, "one": one}


def _org(kind, pk):
    return get_object_or_404(Organisation, pk=pk, kind=kind)


def _first_error(exc: ValidationError) -> str:
    name, errors = next(iter(exc.message_dict.items()))
    return errors[0] if name == "__all__" else f"{name.replace('_', ' ').capitalize()}: {errors[0]}"


def amount(text: str):
    """1,250.50 -> Decimal. None when empty; ValueError when it is not an amount."""
    if not text:
        return None
    try:
        v = Decimal(text.replace(",", "").replace(" ", ""))
    except InvalidOperation as exc:
        raise ValueError from exc
    if not v.is_finite() or v < 0 or v >= Decimal(10) ** 10:
        raise ValueError
    return v.quantize(Decimal("0.01"))


def currency(text: str) -> str:
    text = text.upper()
    if len(text) != 3 or not text.isascii() or not text.isalpha():
        raise ValueError
    return text


def _tell_people(org, subject, body):
    for p in org.people.all():
        if p.active and perms.has_perm(p, "workspace.view"):
            mailer.queue(p.email, subject, f"Hello {p.name},\n\n{body}\n\nOpen your area: {settings.CONSOLE_URL}/workspace/")


# ---------- the staff side ----------
@for_kind("view")
@require_GET
def org_list(request, kind):
    rows = Organisation.objects.filter(kind=kind).prefetch_related("contracts", "tasks", "people")
    return render(request, "console/orgs.html", {**_words(kind), "may_manage": perms.has_perm(request.person, f"{AREAS[kind][0]}.manage"), "orgs": [
        {"o": o, "people": len(o.people.all()), "running": [c for c in o.contracts.all() if c.state == "running"], "ending": any(c.ending_soon for c in o.contracts.all()),
         "waiting": sum(1 for t in o.tasks.all() if t.state == "done"), "late": sum(1 for t in o.tasks.all() if t.late)} for o in rows]})


@for_kind("view")
@require_GET
def org_detail(request, kind, pk):
    o = _org(kind, pk)
    web.log(request, f"{AREAS[kind][0]}.view", o.name)
    return render(request, "console/org.html", {**_words(kind), "o": o, "may_manage": perms.has_perm(request.person, f"{AREAS[kind][0]}.manage"),
                                                "figures": partner_totals(o) if kind == "partner" else None, "file_types": ",".join(sorted(FILE_TYPES)),
                                                "may_add_people": perms.has_perm(request.person, "people.invite")})


@for_kind("manage")
def org_form(request, kind, pk=None):
    o = _org(kind, pk) if pk else Organisation(kind=kind)
    cohorts, away = web.cohort_names() if kind == "partner" else {}, False
    if kind == "partner" and not cohorts:
        away = not _portal_ok()
    if request.method == "POST":
        for f, n in (("name", 200), ("contact_name", 200), ("contact_email", 254), ("notes", 5000)):
            setattr(o, f, web.field(request, f, n))
        o.active = request.POST.get("active") != "0"
        if kind == "partner" and not away:
            o.cohort_ids = [int(i) for i in request.POST.getlist("cohort") if i in cohorts]
        try:
            o.full_clean()
        except ValidationError as exc:
            messages.error(request, _first_error(exc))
        else:
            o.save()
            web.log(request, f"{AREAS[kind][0]}.save", o.name)
            messages.success(request, f"{o.name} saved.")
            return redirect(f"{kind}_detail", pk=o.pk)
    return render(request, "console/org_form.html", {**_words(kind), "o": o, "away": away, "cohorts": [(i, n, int(i) in o.cohort_ids) for i, n in cohorts.items()]},
                  status=400 if request.method == "POST" else 200)


def _portal_ok():
    try:
        portal_client.cohorts()
        return True
    except portal_client.PortalUnavailable:
        return False


@for_kind("manage")
@require_POST
def contract_save(request, kind, pk):
    o, cid = _org(kind, pk), request.POST.get("id", "")
    c = get_object_or_404(o.contracts, pk=cid) if cid.isdigit() else Contract(org=o)
    if request.POST.get("action") == "delete" and c.pk:
        title = c.title
        c.delete()
        web.log(request, f"{AREAS[kind][0]}.contract.delete", f"{o.name}: {title}")
        messages.success(request, f"Contract “{title}” deleted.")
        return redirect(f"{kind}_detail", pk=pk)
    try:
        c.title, c.terms = web.field(request, "title", 300), web.field(request, "terms", 10000)
        c.starts_on, c.ends_on = web.day(web.field(request, "starts_on", 10)), web.day(web.field(request, "ends_on", 10))
        c.amount, c.currency = amount(web.field(request, "amount", 30)), currency(web.field(request, "currency", 3) or "USD")
        if c.starts_on and c.ends_on and c.ends_on < c.starts_on:
            raise ValidationError({"ends_on": "The last day is before the first day."})
        c.full_clean()
    except ValidationError as exc:
        messages.error(request, _first_error(exc))
    except ValueError:
        messages.error(request, "Check the dates and the amount. An amount looks like 1250.50, and a currency like USD.")
    else:
        c.save()
        web.log(request, f"{AREAS[kind][0]}.contract", f"{o.name}: {c.title}")
        messages.success(request, f"Contract “{c.title}” saved. {o.name} sees it in its area.")
    return redirect(f"{kind}_detail", pk=pk)


@for_kind("manage")
@require_POST
def task_save(request, kind, pk):
    o, tid, action = _org(kind, pk), request.POST.get("id", ""), request.POST.get("action", "save")
    t = get_object_or_404(o.tasks, pk=tid) if tid.isdigit() else OrgTask(org=o)
    t.updated_by, new = request.person.email, t.pk is None
    if not new and action == "delete":
        title = t.title
        t.delete()
        web.log(request, f"{AREAS[kind][0]}.task.delete", f"{o.name}: {title}")
        messages.success(request, f"Task “{title}” deleted.")
        return redirect(f"{kind}_detail", pk=pk)
    if not new and action in ("accept", "return"):
        note = web.field(request, "note", 2000)
        if action == "return" and not note:
            messages.error(request, "Write what is missing, so they know what to do.")
            return redirect(f"{kind}_detail", pk=pk)
        t.state, t.note = ("accepted", note or t.note) if action == "accept" else ("doing", note)
        t.save()
        _tell_people(o, f"LIL: “{t.title}” {'is accepted' if action == 'accept' else 'needs more work'}",
                     f"The task “{t.title}” {'is accepted. Thank you.' if action == 'accept' else 'came back to you.'}" + (f"\n\n{note}" if note else ""))
        messages.success(request, "Accepted." if action == "accept" else f"Sent back to {o.name}.")
    else:
        t.title, t.detail = web.field(request, "title", 300), web.field(request, "detail", 5000)
        try:
            t.due_on = web.day(web.field(request, "due_on", 10))
            t.full_clean()
        except (ValidationError, ValueError) as exc:
            messages.error(request, _first_error(exc) if isinstance(exc, ValidationError) else "Give the day as a date.")
            return redirect(f"{kind}_detail", pk=pk)
        t.save()
        if new:
            _tell_people(o, f"LIL: a new task for {o.name}", f"There is a new task for {o.name}: “{t.title}”." + (f" It is due on {t.due_on:%d %B %Y}." if t.due_on else ""))
        messages.success(request, f"Task “{t.title}” saved." + (f" The people of {o.name} get an email." if new and o.people.exists() else ""))
    web.log(request, f"{AREAS[kind][0]}.task", f"{o.name}: {t.title}", {"state": t.state})
    return redirect(f"{kind}_detail", pk=pk)


def _keep_file(request, org, from_org):
    f = request.FILES.get("file")
    if not f:
        messages.error(request, "Choose a file.")
        return
    name = f.name.replace("\\", "/").rsplit("/", 1)[-1][-200:]
    if not any(name.lower().endswith(x) for x in FILE_TYPES):
        messages.error(request, "This kind of file is not accepted. Use " + ", ".join(sorted(x[1:] for x in FILE_TYPES)) + ".")
    elif f.size > FILE_LIMIT or f.size == 0:
        messages.error(request, "The file is empty." if not f.size else "The file is larger than 10 MB.")
    elif org.files.count() >= 200:
        messages.error(request, "There are 200 files already. Delete some first.")
    else:
        OrgFile.objects.create(org=org, name=name, size=f.size, data=f.read(), by=request.person.email, from_org=from_org)
        web.log(request, "workspace.file" if from_org else f"{AREAS[org.kind][0]}.file", f"{org.name}: {name}")
        messages.success(request, f"{name} added.")


@for_kind("manage")
@require_POST
def file_add(request, kind, pk):
    o = _org(kind, pk)
    _keep_file(request, o, False)
    return redirect(f"{kind}_detail", pk=pk)


@for_kind("view")
@require_GET
def file_get(request, kind, pk, fid):
    f = get_object_or_404(OrgFile, pk=fid, org=_org(kind, pk))
    web.log(request, f"{AREAS[kind][0]}.file.open", f"{f.org.name}: {f.name}")
    return web.attachment(bytes(f.data), f.name)


@for_kind("manage")
@require_POST
def file_delete(request, kind, pk, fid):
    f = get_object_or_404(OrgFile, pk=fid, org=_org(kind, pk))
    web.log(request, f"{AREAS[kind][0]}.file.delete", f"{f.org.name}: {f.name}")
    f.delete()
    messages.success(request, f"{f.name} deleted.")
    return redirect(f"{kind}_detail", pk=pk)


# ---------- the organisation's own side ----------
def partner_totals(org):
    """Totals for the partner's cohorts, never a name. None when the learning system does not answer."""
    if not org.cohort_ids:
        return {"cohorts": [], "all": {"learners": 0}, "min": options.number("totals_min")}
    try:
        return portal_client.get("totals", cohorts=",".join(map(str, org.cohort_ids)), min=options.number("totals_min"))
    except portal_client.PortalUnavailable:
        return None


def _mine(request) -> Organisation:
    o = request.person.org
    if not o or not o.active:
        raise Http404
    return o


@perms.require("workspace.view")
@require_GET
def workspace(request):
    o = _mine(request)
    web.log(request, "workspace.view", o.name)
    return render(request, "console/workspace.html", {"o": o, "may_update": perms.has_perm(request.person, "workspace.update"),
                                                      "figures": partner_totals(o) if o.kind == "partner" else None, "file_types": ",".join(sorted(FILE_TYPES))})


@perms.require("workspace.update")
@require_POST
def workspace_task(request, tid):
    o = _mine(request)
    t = get_object_or_404(o.tasks, pk=tid, state__in=["open", "doing"])
    state, note = request.POST.get("state"), web.field(request, "note", 2000)
    if state not in ("doing", "done"):
        raise Http404
    t.state, t.updated_by = state, request.person.email
    t.note = note or t.note
    t.save()
    web.log(request, "workspace.task", f"{o.name}: {t.title}", {"state": state})
    if state == "done":
        from .models import Person
        for p in Person.objects.all():
            if p.active and perms.has_perm(p, f"{AREAS[o.kind][0]}.manage"):
                mailer.queue(p.email, f"LIL Console: {o.name} finished “{t.title}”", f"Hello {p.name},\n\n{o.name} says that “{t.title}” is done." + (f"\n\n{note}" if note else "")
                             + f"\n\nAccept it or send it back: {settings.CONSOLE_URL}/{AREAS[o.kind][1]}/{o.pk}/")
    messages.success(request, "LIL looks at it now." if state == "done" else "Marked as in progress.")
    return redirect("workspace")


@perms.require("workspace.update")
@require_POST
def workspace_file_add(request):
    _keep_file(request, _mine(request), True)
    return redirect("workspace")


@perms.require("workspace.view")
@require_GET
def workspace_file(request, fid):
    f = get_object_or_404(OrgFile, pk=fid, org=_mine(request))
    web.log(request, "workspace.file.open", f"{f.org.name}: {f.name}")
    return web.attachment(bytes(f.data), f.name)
