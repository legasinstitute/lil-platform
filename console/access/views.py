"""The Console's own pages: dashboard, live figures, signing in and out, the second factor, sync, audit log, settings."""
from __future__ import annotations

import json
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import audit, crypto, live, mailer, options, perms, security, sync, web
from .models import AuditEntry, Authenticator, ChangeRecord, ConsoleSetting, SyncState


def healthz(request):
    return HttpResponse("ok", content_type="text/plain")


# ---------- signing in and out ----------
def goodbye(request):
    return render(request, "console/goodbye.html", {})


def console_logout(request):
    """End the Console session and the Cloudflare Access session, so that the next visit starts at the email code again."""
    from django.contrib.auth import logout as django_logout
    django_logout(request)
    if settings.REQUIRE_CF_ACCESS:
        return redirect(f"https://{settings.CF_ACCESS_TEAM_DOMAIN}/cdn-cgi/access/logout")
    return redirect("goodbye")


def console_login(request):
    """With Cloudflare Access on, the gate has signed the person in already. Local work uses the LIL account."""
    if settings.REQUIRE_CF_ACCESS:
        return redirect("dashboard")
    from mozilla_django_oidc.views import OIDCAuthenticationRequestView
    return OIDCAuthenticationRequestView.as_view()(request)


# ---------- dashboard ----------
@web.login_required_person
@require_GET
def dashboard(request):
    p = request.person
    return render(request, "console/dashboard.html", {"tiles": live.tiles(p), "nothing": not p.is_owner and not perms.effective_grants(p), "at": timezone.now()})


@web.login_required_person
@require_GET
def live_figures(request):
    """What the open page asks for every half minute: the figures, and whether this person's permissions changed."""
    return JsonResponse({"tiles": live.tiles(request.person), "signature": live.signature(request.person), "at": timezone.localtime().strftime("%H:%M:%S")})


# ---------- the second factor ----------
def _after_check(request):
    """Back to what the person was doing. A form that waited is shown for one last press, never sent by itself."""
    r = security.resume(request)
    page = request.session.pop("reauth_next", "/")
    if r:
        return render(request, "console/resume.html", {"path": r["path"], "fields": [(k, v) for k, vs in r["data"].items() for v in vs], "back": page})
    return redirect(page if page.startswith("/") and not page.startswith("//") else "/")


@web.login_required_person
def reauth(request):
    """Prove that it is still you: at each new session, and before a risky action."""
    p = request.person
    request.mfa_page = True
    has = set(p.authenticators.values_list("kind", flat=True))
    if not has:
        if settings.REQUIRE_MFA:
            return redirect("security")
        if request.method == "POST":  # tests and local work without a second factor
            request.session["reauth_at"] = timezone.now().timestamp()
            return _after_check(request)
        return render(request, "console/reauth.html", {"plain": True})
    if request.GET.get("done") and security.session_ok(request) and perms.recently_authenticated(request):
        return _after_check(request)
    if request.method == "POST":
        if security.locked(p):
            messages.error(request, f"Too many wrong codes. Wait {security.LOCK_MINUTES} minutes, or use a passkey.")
        elif security.app_ok(p, request.POST.get("code", "")):
            return _confirmed(request, "app")
        elif security.recovery_ok(p, request.POST.get("code", "")):
            left = p.recovery_codes.filter(used_at__isnull=True).count()
            security.tell(p, f"a recovery code was used ({left} left)")
            messages.warning(request, f"That was a recovery code. You have {left} left. Make new ones under your name.")
            return _confirmed(request, "recovery code")
        else:
            shut = security.failed(p)
            web.log(request, "console.mfa.wrong", p.email)
            messages.error(request, f"Too many wrong codes. Wait {security.LOCK_MINUTES} minutes." if shut else "That code is not right. Codes change every 30 seconds.")
    return render(request, "console/reauth.html", {"has": has, "codes": p.recovery_codes.filter(used_at__isnull=True).exists(), "risky": security.session_ok(request)},
                  status=400 if request.method == "POST" else 200)


def _confirmed(request, how):
    security.cleared(request.person)
    security.confirmed(request)
    web.log(request, "console.mfa.ok", request.person.email, {"with": how})
    return _after_check(request)


def _json(request):
    try:
        data = json.loads(request.body)
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def _may_add(request):
    """The first passkey can be added right after the email code. Any other needs a fresh check first."""
    return not request.person.authenticators.exists() or perms.recently_authenticated(request)


@web.login_required_person
def security_page(request):
    p = request.person
    request.mfa_page = True
    first = not p.authenticators.exists()
    if not first and settings.REQUIRE_MFA and not security.session_ok(request):
        security.remember(request, "/security/")
        return redirect("reauth")
    secret = request.session.get("app_secret")
    ctx = {"first": first, "authenticators": p.authenticators.all(), "codes_left": p.recovery_codes.filter(used_at__isnull=True).count(),
           "new_codes": request.session.pop("new_codes", None), "areas": None}
    if secret:
        import segno
        ctx |= {"secret": " ".join(secret[i:i + 4] for i in range(0, len(secret), 4)), "qr": segno.make(security.app_uri(p, secret), error="m").svg_data_uri(scale=5, border=3)}
    from .people import _summary
    ctx["areas"] = _summary(p)
    return render(request, "console/security.html", ctx)


def _added(request, a):
    """After a new passkey or app: the person has proven themselves, gets recovery codes the first time, and an email."""
    p = request.person
    web.log(request, "console.mfa.added", p.email, {"kind": a.kind, "name": a.label})
    security.tell(p, f"a new {a.get_kind_display().lower()} was added ({a.label})")
    security.confirmed(request)
    if not p.recovery_codes.filter(used_at__isnull=True).exists():
        request.session["new_codes"] = security.new_recovery_codes(p)


@web.login_required_person
@require_POST
def passkey(request, step):
    """The four steps that the page's script asks for: options and answer, to add a passkey or to check one."""
    p = request.person
    if step in ("add-options", "add"):
        if not _may_add(request):
            security.remember(request, "/security/")
            request.session.pop("resume", None)
            return JsonResponse({"go": reverse("reauth")}, status=403)
        if step == "add-options":
            return HttpResponse(security.register_options(request, p), content_type="application/json")
        data = _json(request)
        a = security.register_finish(request, p, data.get("credential") or {}, str(data.get("label") or "").strip())
        if not a:
            return JsonResponse({"error": "This passkey could not be added. Try again, or use an authenticator app."}, status=400)
        _added(request, a)
        return JsonResponse({"go": reverse("security")})
    if step == "check-options":
        return HttpResponse(security.check_options(request, p), content_type="application/json")
    if step == "check":
        if not security.check_finish(request, p, _json(request).get("credential") or {}):
            web.log(request, "console.mfa.wrong", p.email, {"with": "passkey"})
            return JsonResponse({"error": "The passkey was not accepted. Try again."}, status=400)
        security.cleared(p)
        security.confirmed(request)
        web.log(request, "console.mfa.ok", p.email, {"with": "passkey"})
        return JsonResponse({"go": reverse("reauth") + "?done=1"})
    raise Http404


@web.login_required_person
@require_POST
def app_setup(request):
    """Add an authenticator app: show the secret, then ask for one code to prove that it works."""
    p, secret = request.person, request.session.get("app_secret")
    if not _may_add(request):
        security.remember(request, "/security/")
        request.session.pop("resume", None)
        return redirect("reauth")
    action = request.POST.get("action")
    if action == "start":
        request.session["app_secret"] = security.new_app_secret()
    elif action == "stop":
        request.session.pop("app_secret", None)
    elif secret:
        if security.locked(p):
            messages.error(request, f"Too many wrong codes. Wait {security.LOCK_MINUTES} minutes.")
            return redirect("security")
        step = security.matching_step(secret, request.POST.get("code", ""))
        if not step:
            security.failed(p)
            messages.error(request, "That code is not right. Check that the clock of your phone is set by itself, and try the next code.")
        else:
            a = Authenticator.objects.create(person=p, kind="app", label=web.field(request, "label", 80) or "Authenticator app", secret=crypto.seal(secret), counter=step)
            request.session.pop("app_secret")
            security.cleared(p)
            _added(request, a)
            messages.success(request, "The app works.")
    return redirect("security")


@web.login_required_person
@require_POST
def authenticator_remove(request, pk):
    p = request.person
    a = get_object_or_404(Authenticator, pk=pk, person=p)
    if not perms.recently_authenticated(request):
        security.remember(request, "/security/")
        return redirect("reauth")
    if p.authenticators.count() == 1 and settings.REQUIRE_MFA:
        messages.error(request, "This is your only one. Add another one first.")
        return redirect("security")
    a.delete()
    web.log(request, "console.mfa.removed", p.email, {"name": a.label})
    security.tell(p, f"a {a.get_kind_display().lower()} was removed ({a.label})")
    messages.success(request, f"{a.label} is removed.")
    return redirect("security")


@web.login_required_person
@require_POST
def recovery_codes(request):
    p = request.person
    if not p.authenticators.exists():
        return redirect("security")
    if not perms.recently_authenticated(request):
        security.remember(request, "/security/")
        return redirect("reauth")
    request.session["new_codes"] = security.new_recovery_codes(p)
    web.log(request, "console.mfa.codes", p.email)
    security.tell(p, "new recovery codes were made, and the old ones stopped working")
    return redirect("security")


# ---------- sync ----------
@perms.require("console.sync.view")
@require_GET
def sync_page(request):
    states = [{"s": s, "name": sync.LABELS.get(s.system, s.system), "old": s.system != "nightly" and s.at < timezone.now() - timedelta(minutes=5)}
              for s in SyncState.objects.all()]
    return render(request, "console/sync.html", {
        "states": states, "refresh": "/sync/", "mails": mailer.waiting(),
        "refused": ChangeRecord.objects.filter(status="failed", at__gte=timezone.now() - timedelta(days=7))[:30]})


# ---------- audit log ----------
def _entries(request):
    who, what, qs = (request.GET.get("who") or "").strip()[:254], (request.GET.get("what") or "").strip()[:200], AuditEntry.objects.all()
    if who:
        qs = qs.filter(actor_email__icontains=who)
    if what:
        qs = qs.filter(action__icontains=what) | qs.filter(target__icontains=what)
    span = {}
    for name, op in (("since", "at__date__gte"), ("until", "at__date__lte")):
        try:
            d = web.day(request.GET.get(name) or "")
        except ValueError:
            d = None
        if d:
            qs, span[name] = qs.filter(**{op: d}), d.isoformat()
    return qs, {"who": who, "what": what, **span}


@perms.require("audit.view")
@require_GET
def audit_log(request):
    qs, f = _entries(request)
    page, total = web.page_number(request), qs.count()
    ok, bad = audit.verify_recent()
    keep = request.GET.copy()
    keep.pop("page", None)
    return render(request, "console/audit.html", {
        "entries": qs[(page - 1) * 100:page * 100], "f": f, "page": page, "total": total, "has_prev": page > 1, "has_next": page * 100 < total, "keep": keep.urlencode(),
        "chain_ok": ok, "bad_seq": bad, "nightly": SyncState.objects.filter(system="nightly").first(), "may_export": perms.has_perm(request.person, "audit.export")})


@perms.require("audit.export")
@require_GET
def audit_export(request):
    qs, f = _entries(request)
    web.log(request, "audit.export", "log", {k: v for k, v in f.items() if v})
    return web.csv_file("LIL-audit-log", ["Number", "Time (UTC)", "Who", "What", "On", "Details", "Address", "Fingerprint"],
                        ([e.seq, e.at.isoformat(), e.actor_email, e.action, e.target, json.dumps(e.detail, sort_keys=True) if e.detail else "", e.ip, e.entry_hash] for e in qs[:100_000]))


# ---------- settings ----------
@perms.require("console.settings.edit")
def settings_page(request):
    values, wrong = {o.key: options.get(o.key) for o in options.OPTIONS}, []
    if request.method == "POST":
        typed = {o.key: web.field(request, o.key, 254) for o in options.OPTIONS}
        wrong = [w for o in options.OPTIONS if (w := options.problem(o, typed[o.key]))]
        changed = {k: v for k, v in typed.items() if v != values[k]}
        if not wrong:
            for k, v in changed.items():
                ConsoleSetting.objects.update_or_create(key=k, defaults={"value": v, "updated_by": request.person.email})
            if changed:
                web.log(request, "console.settings.save", ", ".join(changed), changed)
            messages.success(request, "Settings saved." if changed else "Nothing was different.")
            return redirect("settings")
        values = typed
        for w in wrong:
            messages.error(request, w)
    return render(request, "console/settings.html", {"options": [(o, values[o.key]) for o in options.OPTIONS]}, status=400 if wrong else 200)
