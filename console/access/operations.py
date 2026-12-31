"""Running LIL: finance, incidents, service health, backups."""
from __future__ import annotations

import calendar

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import live, mailer, monitor, orgs, perms, web
from .models import FinanceEntry, Incident, Organisation

CATEGORIES = ["Servers", "Email", "Software", "Salaries", "Tutors", "Vendors", "Marketing", "Bank fees", "Donation", "Grant", "Partner payment", "Other"]


# ---------- finance ----------
def _month(request):
    try:
        y, m = (int(x) for x in (request.GET.get("month") or request.POST.get("month") or "").split("-"))
        return timezone.localdate().replace(year=y, month=m, day=1)
    except (ValueError, OverflowError):
        return timezone.localdate().replace(day=1)


@perms.require("finance.view")
@require_GET
def finance(request):
    return _finance_page(request, _month(request))


def _finance_page(request, first, typed=None, status=200):
    last = first.replace(day=calendar.monthrange(first.year, first.month)[1])
    rows = FinanceEntry.objects.filter(on__range=(first, last)).select_related("org")
    good = [e for e in rows if not e.cancelled_at]
    by = {}
    for e in good:
        by.setdefault((e.get_flow_display(), e.category, e.currency), []).append(e.amount)
    before = first.replace(year=first.year - 1, month=12) if first.month == 1 else first.replace(month=first.month - 1)
    after = first.replace(year=first.year + 1, month=1) if first.month == 12 else first.replace(month=first.month + 1)
    year = FinanceEntry.objects.filter(on__year=first.year, cancelled_at__isnull=True)
    return render(request, "console/finance.html", status=status, context={
        "first": first, "before": before, "after": after, "entries": rows, "typed": typed or {"on": timezone.localdate().isoformat(), "currency": "USD", "flow": "out"},
        "money_in": live.money([e for e in good if e.flow == "in"]), "money_out": live.money([e for e in good if e.flow == "out"]).replace("-", ""), "net": live.money(good), "year": live.money(year),
        "groups": [{"flow": k[0], "category": k[1], "total": f"{k[2]} {sum(v):,.2f}", "n": len(v)} for k, v in sorted(by.items())],
        "categories": CATEGORIES, "orgs": Organisation.objects.all(), "may_manage": perms.has_perm(request.person, "finance.manage")})


@perms.require("finance.manage")
@require_POST
def finance_add(request):
    t = {k: web.field(request, k, 300) for k in ("on", "flow", "category", "amount", "currency", "org", "note")}
    e = FinanceEntry(flow=t["flow"], category=t["category"], note=t["note"], by=request.person.email,
                     org=Organisation.objects.filter(pk=t["org"]).first() if t["org"].isdigit() else None)
    try:
        e.on, e.amount, e.currency = web.day(t["on"]), orgs.amount(t["amount"]), orgs.currency(t["currency"])
        if not e.on or not e.amount:
            raise ValueError
        e.full_clean()
    except (ValueError, ValidationError):
        messages.error(request, "Not recorded. Give a date, a category, and an amount like 1250.50 with a currency like USD.")
        return _finance_page(request, _month(request), t, 400) if perms.has_perm(request.person, "finance.view") else redirect("dashboard")
    e.save()
    web.log(request, "finance.record", str(e), {"category": e.category, "note": e.note})
    messages.success(request, f"Recorded: {e.get_flow_display().lower()}, {e.currency} {e.amount:,.2f}, {e.category}.")
    return redirect(f"/finance/?month={e.on:%Y-%m}")


@perms.require("finance.manage")
@require_POST
def finance_cancel(request, pk):
    e = get_object_or_404(FinanceEntry, pk=pk, cancelled_at__isnull=True)
    e.cancelled_at, e.cancelled_by = timezone.now(), request.person.email
    e.save(update_fields=["cancelled_at", "cancelled_by"])
    web.log(request, "finance.cancel", str(e))
    messages.success(request, "Cancelled. It stays in the list, but does not count.")
    return redirect(f"/finance/?month={e.on:%Y-%m}")


# ---------- incidents ----------
@perms.require("incidents.view")
@require_GET
def incidents(request):
    return render(request, "console/incidents.html", {"open": Incident.objects.exclude(state="closed").prefetch_related("updates"), "closed": Incident.objects.filter(state="closed")[:50],
                                                      "levels": Incident.LEVELS, "may_manage": perms.has_perm(request.person, "incidents.manage")})


@perms.require("incidents.manage")
@require_POST
def incident_new(request):
    title, text, level = web.field(request, "title", 200), web.field(request, "text", 5000), request.POST.get("level")
    back = "incidents" if perms.has_perm(request.person, "incidents.view") else "dashboard"
    if not title or not text or level not in dict(Incident.LEVELS):
        messages.error(request, "Give a title, how serious it is, and what you know so far.")
        return redirect(back)
    i = Incident.objects.create(title=title, level=level, opened_by=request.person.email)
    i.updates.create(by=request.person.name, text=text, state="open")
    web.log(request, "incidents.open", title, {"level": level})
    if level in ("high", "critical"):
        mailer.tell_owners(f"LIL incident ({i.get_level_display().lower()}): {title}", f"{request.person.name} opened an incident.\n\n{title}\n\n{text}")
        mailer.send_due()
    messages.success(request, "Incident opened." + (" The Owners get an email." if level in ("high", "critical") else ""))
    return redirect("incident_detail", pk=i.pk) if back == "incidents" else redirect(back)


@perms.require("incidents.view")
@require_GET
def incident_detail(request, pk):
    return render(request, "console/incident.html", {"i": get_object_or_404(Incident, pk=pk), "states": Incident.STATES, "levels": Incident.LEVELS,
                                                     "may_manage": perms.has_perm(request.person, "incidents.manage")})


@perms.require("incidents.manage")
@require_POST
def incident_update(request, pk):
    i, text, state, level = get_object_or_404(Incident, pk=pk), web.field(request, "text", 5000), request.POST.get("state"), request.POST.get("level")
    if state not in dict(Incident.STATES) or level not in dict(Incident.LEVELS):
        raise Http404
    if not text:
        messages.error(request, "Write what changed.")
        return redirect("incident_detail", pk=pk)
    i.updates.create(by=request.person.name, text=text, state=state if state != i.state else "")
    i.state, i.level, i.closed_at = state, level, timezone.now() if state == "closed" else None
    i.save()
    web.log(request, "incidents.update", i.title, {"state": state, "level": level})
    messages.success(request, "Incident closed." if state == "closed" else "Update added.")
    return redirect("incident_detail", pk=pk)


# ---------- live states ----------
@perms.require("health.view")
@require_GET
def health(request):
    return render(request, "console/health.html", {"rows": monitor.checks(backups=False), "refresh": "/health/"})


@perms.require("backups.view")
@require_GET
def backups(request):
    return render(request, "console/backups.html", {"rows": monitor.checks(backups=True), "refresh": "/backups/"})
