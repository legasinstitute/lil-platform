"""People, their permissions, roles, and the invitation. One form adds and changes a person (ADR 0004)."""
from __future__ import annotations

from datetime import timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import catalogue, context, live, options, perms, security, sync, web
from .models import Grant, Organisation, Person, Role

KINDS = {k: label for k, label, _ in catalogue.KINDS}
# A partner sees totals only, so nothing that shows a learner's name or work can be given to one.
NOT_FOR_PARTNERS = {"learners", "documents", "help", "cohorts", "people"}


# ---------- giving permissions ----------
def scopes_of(person, role: str = ""):
    """The courses and paths a person is limited to. An empty list means no limit."""
    g = [g for g in person.grants.all() if (not role or g.from_role == role) and catalogue.exists(g.permission) and catalogue.BY_KEY[g.permission].scopable]
    return sorted({(x.scope_type, x.scope_id) for x in g if x.scope_type}) if g and all(x.scope_type for x in g) else []


def wanted_grants(keys, scopes):
    """The exact (permission, scope type, scope id) rows for a set of ticks and a limit."""
    return {(k, t, i) for k in keys for t, i in (scopes if scopes and catalogue.BY_KEY[k].scopable else [("", "")])}


def set_grants(editor, target, keys, scopes, role=""):
    """Make the target hold these permissions. Rows that the editor could not give are never touched.
    Returns (added, taken away, refused keys)."""
    target.grants.filter(expires_at__lte=timezone.now()).delete()
    want = wanted_grants(keys, scopes)
    have = {(g.permission, g.scope_type, g.scope_id): g for g in target.grants.all()}
    refused = sorted({k for k, t, i in want - set(have) if not perms.may_give(editor, k, t, i)})
    if refused:
        return [], [], refused
    added = [Grant(person=target, permission=k, scope_type=t, scope_id=i, granted_by=editor.email, from_role=role) for k, t, i in sorted(want - set(have))]
    gone = [g for row, g in have.items() if row not in want and perms.may_give(editor, *row)]
    Grant.objects.bulk_create(added)
    Grant.objects.filter(pk__in=[g.pk for g in gone]).delete()
    kept = [g.pk for row, g in have.items() if row in want and g.from_role != role]
    Grant.objects.filter(pk__in=kept).update(from_role=role)
    return [str(g) for g in added], [str(g) for g in gone], []


# ---------- the list ----------
@perms.require("people.view")
@require_GET
def people(request):
    web.log(request, "people.view", "list")
    kind = request.GET.get("kind", "")
    rows = Person.objects.select_related("org").prefetch_related("grants")
    if kind in KINDS:
        rows = rows.filter(kind=kind)
    return render(request, "console/people.html", {"people": [_row(p) for p in rows], "kind": kind, "kinds": KINDS.items(),
                                                   "may_add": perms.has_perm(request.person, "people.invite")})


def _row(p):
    roles = sorted({g.from_role for g in p.grants.all() if g.from_role})
    return {"p": p, "kind": KINDS.get(p.kind, p.kind), "does": "Everything" if p.is_owner else ", ".join(roles) or (f"{len({g.permission for g in p.grants.all()})} permissions" if p.grants.all() else "Nothing yet"),
            "door": door(p)}


def door(p):
    """Can this person come in right now, in words?"""
    if p.state == "suspended":
        return ("bad", "Suspended")
    if p.ended:
        return ("", "Access ended")
    if not p.door_open:
        return ("warn", "Being let in")
    if p.last_seen_at:
        return ("ok", "Active")
    return ("", "Invited, not signed in yet" if p.invite_sent_at else "Not signed in yet")


# ---------- the form ----------
def _blank(request, target=None):
    """What the form shows at first."""
    if target:
        return {"name": target.name, "email": target.email, "kind": target.kind, "title": target.title, "org": str(target.org_id or ""), "note": target.invite_note,
                "ends_on": timezone.localtime(target.ends_at).date().isoformat() if target.ends_at else "",
                "keys": {g.permission for g in perms.effective_grants(target)}, "scopes": scopes_of(target),
                "role": next((g.from_role for g in target.grants.all() if g.from_role), "")}
    org = Organisation.objects.filter(pk=request.GET["org"]).first() if request.GET.get("org", "").isdigit() else None
    kind = org.kind if org else "staff"
    return {"name": "", "email": "", "kind": kind, "title": "", "org": str(org.pk) if org else "", "note": "", "ends_on": "", "keys": set(), "scopes": [], "role": ""}


def _typed(request, target=None):
    p = request.POST
    limited = p.get("reach") == "some"
    scopes = [("course", c) for c in p.getlist("course")] + [("path", c) for c in p.getlist("path")] if limited else []
    f = {"name": web.field(request, "name", 200), "email": (target.email if target else web.field(request, "email", 254).lower()),
            "kind": p.get("kind", ""), "title": web.field(request, "title", 160), "org": p.get("org", ""), "note": web.field(request, "note", 500),
            "ends_on": web.field(request, "ends_on", 10), "keys": {k for k in p.getlist("perm") if catalogue.exists(k) and k != "people.grant_owner"}, "scopes": scopes,
            "limited": limited, "role": p.get("role", "") if Role.objects.filter(name=p.get("role", "")).exists() else ""}
    now = _blank(request, target)
    if target and not perms.has_perm(request.person, "people.edit"):  # may only change permissions
        f.update({k: now[k] for k in ("name", "kind", "title", "org", "note", "ends_on")})
    if not perms.has_perm(request.person, "people.grant"):  # may only change the details
        f.update(keys=now["keys"], scopes=now["scopes"], role=now["role"], limited=bool(now["scopes"]))
    return f


def _problems(f, target):
    out = []
    if not f["name"] or len(f["name"]) > 160:
        out.append("Give a name of up to 160 characters.")
    if not target:
        try:
            validate_email(f["email"])
            if Person.objects.filter(email__iexact=f["email"]).exists():
                out.append("Somebody with this email address is on the list already.")
        except ValidationError:
            out.append("Enter a valid email address.")
    if f["kind"] not in KINDS:
        out.append("Choose what kind of person this is.")
    org = Organisation.objects.filter(pk=f["org"]).first() if f["org"].isdigit() else None
    outside = f["kind"] in ("vendor", "partner")
    if outside and (not org or org.kind != f["kind"]):
        out.append(f"Choose the {f['kind']} organisation. If it is not in the list, add it first under {'Vendors' if f['kind'] == 'vendor' else 'Partners'}.")
    f["org_obj"] = org if outside else None
    if not outside and any(k.startswith("workspace.") for k in f["keys"]):
        out.append("“Own organisation's area” is only for vendors and partners.")
    if f["kind"] == "partner":
        bad = [catalogue.BY_KEY[k].label for k in f["keys"] if catalogue.BY_KEY[k].area in NOT_FOR_PARTNERS]
        if bad:
            out.append("Partners see totals, never learners' names. Untick: " + "; ".join(sorted(bad)) + ".")
    if f.get("limited") and not f["scopes"]:
        out.append("Choose at least one course or path, or choose “All courses”.")
    known = {("course", i) for i, _ in web.course_list()} | {("path", i) for i, _ in web.path_list()}
    if set(f["scopes"]) - known - set(scopes_of(target) if target else []):
        out.append("One of the courses or paths does not exist any more. Choose again.")
    try:
        last = web.day(f["ends_on"])
    except ValueError:
        last = None
        out.append("Give the last day as a date.")
    f["ends_at"] = web.end_of(last)
    if last and last < timezone.localdate():
        out.append("The last day is in the past. To stop access now, use Suspend.")
    if last and target and target.is_owner:
        out.append("An Owner has no last day. Remove the Owner right first.")
    return out


def _form(request, f, target=None, status=200):
    me = request.person
    may_grant = perms.has_perm(me, "people.grant") and not (target and target.is_owner)
    areas = []
    for key, name, items in catalogue.by_area():
        # "Make an Owner" is a button on the person's page, not a tick
        rows = [{"p": p, "on": p.key in f["keys"], "locked": not perms.may_give_some(me, p.key)} for p in items if p.key != "people.grant_owner"]
        if rows:
            areas.append({"key": key, "name": name, "rows": rows})
    chosen = {f"{t}:{i}" for t, i in f["scopes"]}
    roles = [{"name": r.name, "about": r.description, "keys": " ".join(r.permissions)} for r in Role.objects.all()]
    days = options.number("access_days")
    return render(request, "console/person_form.html", status=status, context={
        "f": f, "target": target, "areas": areas, "may_grant": may_grant, "roles": roles, "kinds": catalogue.KINDS,
        "orgs": Organisation.objects.filter(active=True), "limited": bool(f.get("limited") or f["scopes"]),
        "courses": [(i, t, f"course:{i}" in chosen) for i, t in web.course_list()], "paths": [(i, t, f"path:{i}" in chosen) for i, t in web.path_list()],
        "may_edit": target is None or perms.has_perm(me, "people.edit"), "usual_end": (timezone.localdate() + timedelta(days=days)).isoformat() if days else "", "today": timezone.localdate().isoformat()})


def _store(request, f, target):
    """Write the person and the permissions. Returns (person, what changed, refused permission keys)."""
    me, new = request.person, target is None
    p = target or Person(email=f["email"], invited_by=me.email, invite_wanted=True)
    before = {} if new else {k: str(getattr(p, k) or "") for k in ("name", "kind", "title", "org_id", "ends_at")}
    if new or perms.has_perm(me, "people.edit"):
        p.name, p.kind, p.title, p.org, p.ends_at, p.invite_note = f["name"], f["kind"], f["title"], f["org_obj"], f["ends_at"], f["note"]
        p.save()
    changed = {k: str(getattr(p, k) or "") for k in before if str(getattr(p, k) or "") != before[k]}
    added, gone, refused = [], [], []
    if perms.has_perm(me, "people.grant") and not p.is_owner:
        added, gone, refused = set_grants(me, p, f["keys"], f["scopes"], f["role"])
    return p, {**changed, **({"given": added} if added else {}), **({"taken": gone} if gone else {})}, refused


def _refused_words(refused):
    return "You can only give permissions that you hold yourself, with the same limit or less. You cannot give: " + "; ".join(catalogue.BY_KEY[k].label for k in refused) + "."


def _handle(request, target=None):
    """The one form for a new person and for changes: fill in, look at their Console, save."""
    if request.method != "POST":
        return _form(request, _blank(request, target), target)
    f = _typed(request, target)
    wrong = _problems(f, target)
    if wrong:
        for w in wrong:
            messages.error(request, w)
        return _form(request, f, target, 400)
    step = request.POST.get("step")
    if step == "change":
        return _form(request, f, target)
    if step == "preview":
        with transaction.atomic():  # written for a moment, looked at, and rolled back
            p, _, refused = _store(request, f, target)
            page = None if refused else render(request, "console/preview.html", {**_preview(p), "unsaved": True, "hidden": [
                (k, v) for k, vs in request.POST.lists() if k not in ("csrfmiddlewaretoken", "step") for v in vs]})
            transaction.set_rollback(True)
        if refused:
            messages.error(request, _refused_words(refused))
            if target:
                target.refresh_from_db()
            return _form(request, f, target, 403)
        return page
    with transaction.atomic():
        p, what, refused = _store(request, f, target)
        if refused:
            transaction.set_rollback(True)
    if refused:
        messages.error(request, _refused_words(refused))
        return _form(request, f, Person.objects.get(pk=target.pk) if target else None, 403)
    web.log(request, "people.edit" if target else "people.invite", p.email, what)
    sync.people_changed()
    p.refresh_from_db()
    if target:
        messages.success(request, f"Saved. {p.name}'s open pages change within half a minute." if what else "Nothing was different, so nothing changed.")
    elif p.door_open:
        messages.success(request, f"{p.name} can sign in now. The invitation is on its way to {p.email}.")
    else:
        messages.warning(request, f"{p.name} is added. Cloudflare does not let them in yet, so the invitation waits. It goes out by itself as soon as Cloudflare is in step.")
    return redirect("person_detail", pk=p.pk)


@perms.require("people.invite")
def person_new(request):
    return _handle(request)


@perms.require("people.edit", also="people.grant")
def person_edit(request, pk):
    target = _target(request, pk)
    return _handle(request, target)


def _target(request, pk):
    """The person to act on, or 404 when this viewer may not act on them."""
    target = get_object_or_404(Person, pk=pk)
    if not perms.may_handle(request.person, target):
        raise Http404
    return target


# ---------- one person ----------
def _summary(target):
    """What a person may do, area by area, in plain words."""
    rows = {}
    for g in target.grants.all():
        p = catalogue.BY_KEY.get(g.permission)
        if p:
            rows.setdefault(p.area, {}).setdefault(p.label, []).append("" if not g.scope_type else web.scope_name(g.scope_type, g.scope_id))
    return [{"name": name, "rows": [(label, [w for w in limits if w]) for label, limits in rows[key].items()]} for key, name in catalogue.AREAS if key in rows]


@perms.require("people.view")
@require_GET
def person_detail(request, pk):
    target = get_object_or_404(Person.objects.select_related("org"), pk=pk)
    web.log(request, "people.view", f"person:{target.email}")
    me, handle = request.person, perms.may_handle(request.person, target)
    can = {k: handle and perms.has_perm(me, f"people.{k}") for k in ("edit", "grant", "suspend", "remove", "reset_mfa", "invite")}
    return render(request, "console/person.html", {
        "target": target, "kind": KINDS.get(target.kind, target.kind), "areas": _summary(target), "door": door(target), "can": can, "is_me": target.pk == me.pk,
        "may_owner": me.is_owner and target.pk != me.pk, "authenticators": target.authenticators.count()})


def _preview(p):
    return {"who": p, "kind": KINDS.get(p.kind, p.kind), "their_menu": context.menu_for(p), "their_tiles": live.tiles(p), "areas": _summary(p)}


@perms.require("people.view")
@require_GET
def person_preview(request, pk):
    target = get_object_or_404(Person, pk=pk)
    if not perms.may_handle(request.person, target):
        raise Http404  # their figures could be more than this viewer may see
    web.log(request, "people.preview", target.email)
    return render(request, "console/preview.html", {**_preview(target), "unsaved": False})


def _done(request, target, ok, waiting):
    messages.success(request, ok) if sync.people_changed() else messages.warning(request, f"{ok} {waiting}")
    return redirect("person_detail", pk=target.pk)


@perms.require("people.suspend")
@require_POST
def person_suspend(request, pk):
    target = _target(request, pk)
    if target.is_owner:
        messages.error(request, "Owners cannot be suspended. Remove the Owner right first.")
        return redirect("person_detail", pk=pk)
    restoring = target.suspended_at is not None
    target.suspended_at = None if restoring else timezone.now()
    target.save(update_fields=["suspended_at"])
    web.log(request, "people.restore" if restoring else "people.suspend", target.email)
    return _done(request, target, f"{target.name} may come in again." if restoring else f"{target.name} is suspended. The Console refuses them from now on.",
                 "Cloudflare follows by itself as soon as it answers.")


@perms.require("people.remove")
@require_POST
def person_remove(request, pk):
    target = _target(request, pk)
    if target.is_owner or target.pk == request.person.pk:
        messages.error(request, "You cannot remove yourself." if target.pk == request.person.pk else "Remove the Owner right first.")
        return redirect("person_detail", pk=pk)
    problem = sync.retire_tutor(target)
    if problem:
        messages.error(request, f"Not removed, because the learning system did not take {target.name} off its tutors: {problem}. Suspend them now, and remove them later.")
        return redirect("person_detail", pk=pk)
    name, email, user = target.name, target.email, target.user
    target.delete()
    if user:
        user.delete()
    web.log(request, "people.remove", email, {"name": name})
    ok = sync.people_changed()
    messages.success(request, f"{name} is removed. What they did stays in the audit log." + ("" if ok else " Cloudflare follows by itself as soon as it answers."))
    return redirect("people")


@perms.require("people.reset_mfa")
@require_POST
def person_reset_mfa(request, pk):
    target = _target(request, pk)
    if target.pk == request.person.pk:
        return redirect("security")
    security.reset(target)
    security.tell(target, "your passkeys were reset by " + request.person.name)
    web.log(request, "people.reset_mfa", target.email)
    sync.people_changed()
    messages.success(request, f"{target.name} sets up a new passkey at the next sign-in.")
    return redirect("person_detail", pk=pk)


@perms.require("people.invite")
@require_POST
def person_reinvite(request, pk):
    target = _target(request, pk)
    if not target.active:
        messages.error(request, "This person has no access at the moment.")
        return redirect("person_detail", pk=pk)
    Person.objects.filter(pk=pk).update(invite_wanted=True)
    web.log(request, "people.invite.again", target.email)
    return _done(request, target, f"A new invitation goes to {target.email}.", "It goes out by itself as soon as Cloudflare is in step.")


@perms.require("people.grant_owner")
@require_POST
def owner_toggle(request, pk):
    target = get_object_or_404(Person, pk=pk)
    if not request.person.is_owner:
        raise Http404
    others = [p for p in Person.objects.filter(is_owner=True).exclude(pk=pk) if p.active]
    if target.is_owner and not others:
        messages.error(request, "The last Owner cannot be removed.")
        return redirect("person_detail", pk=pk)
    if not target.is_owner and (not target.active or target.kind in ("vendor", "partner")):
        messages.error(request, "Only an active person of LIL itself can be an Owner.")
        return redirect("person_detail", pk=pk)
    target.is_owner = not target.is_owner
    if target.is_owner:
        target.ends_at = None
    target.save(update_fields=["is_owner", "ends_at"])
    web.log(request, "people.grant_owner", target.email, {"is_owner": target.is_owner})
    return _done(request, target, f"{target.name} is an Owner now and can do everything." if target.is_owner else f"{target.name} is not an Owner any more.", "")


# ---------- roles ----------
@perms.require("console.roles.edit")
@require_GET
def roles(request):
    rows = [{"r": r, "people": Person.objects.filter(grants__from_role=r.name).distinct().count(),
             "labels": [catalogue.BY_KEY[k].label for k in r.permissions if catalogue.exists(k)]} for r in Role.objects.all()]
    return render(request, "console/roles.html", {"roles": rows})


@perms.require("console.roles.edit")
def role_edit(request, pk=None):
    role, me = get_object_or_404(Role, pk=pk) if pk else None, request.person
    if role and not me.is_owner and any(not perms.may_give(me, k) for k in role.permissions):
        messages.error(request, "This role holds permissions that you do not hold yourself, so you cannot change it.")
        return redirect("roles")
    holders = list(Person.objects.filter(grants__from_role=role.name).distinct()) if role else []
    name, about, keys = (role.name, role.description, set(role.permissions)) if role else ("", "", set())
    if request.method == "POST":
        name, about = web.field(request, "name", 80) if not (role and role.builtin) else role.name, web.field(request, "about", 300)
        keys = {k for k in request.POST.getlist("perm") if catalogue.exists(k)}
        wrong = []
        if not name:
            wrong.append("Give the role a name.")
        if Role.objects.filter(name__iexact=name).exclude(pk=pk).exists():
            wrong.append("There is a role with this name already.")
        if not keys:
            wrong.append("Tick at least one permission.")
        if "people.grant_owner" in keys:
            wrong.append("Only an Owner makes Owners, one person at a time. It cannot be part of a role.")
        if any(not perms.may_give(me, k) for k in keys):
            wrong.append(_refused_words([k for k in keys if not perms.may_give(me, k)]))
        if not wrong:
            return _role_save(request, role, name, about, keys, holders)
        for w in wrong:
            messages.error(request, w)
    areas = [{"key": a, "name": n, "rows": [{"p": p, "on": p.key in keys, "locked": not perms.may_give(me, p.key)} for p in items if p.key != "people.grant_owner"]}
             for a, n, items in catalogue.by_area()]
    return render(request, "console/role_form.html", {"role": role, "name": name, "about": about, "areas": areas, "holders": holders}, status=400 if request.method == "POST" else 200)


def _role_save(request, role, name, about, keys, holders):
    old_name, old = (role.name, set(role.permissions)) if role else ("", set())
    role = role or Role()
    role.name, role.description, role.permissions, role.edited = name, about, [k for k in catalogue.ALL_KEYS if k in keys], True
    changed, left = 0, []
    with transaction.atomic():
        role.save()
        if old_name and old_name != name:
            Grant.objects.filter(from_role=old_name).update(from_role=name)
        if request.POST.get("holders") == "1" and perms.has_perm(request.person, "people.grant"):
            for p in holders:
                blocked = p.kind == "partner" and any(catalogue.BY_KEY[k].area in NOT_FOR_PARTNERS for k in keys)
                if not perms.may_handle(request.person, p) or p.is_owner or blocked:
                    left.append(p.name)
                    continue
                now = {g.permission for g in p.grants.all()}
                _, _, refused = set_grants(request.person, p, (now - (old - keys)) | keys, scopes_of(p, name), name)
                left += [p.name] if refused else []
                changed += not refused
    web.log(request, "console.role.save", name, {"added": sorted(keys - old), "taken": sorted(old - keys), "people": changed})
    if changed:
        sync.people_changed()
    messages.success(request, f"Role {name} saved." + (f" {changed} {'person' if changed == 1 else 'people'} changed with it." if changed else ""))
    if left:
        messages.warning(request, "Not changed, because you may not give them these permissions: " + ", ".join(left) + ".")
    return redirect("roles")


@perms.require("console.roles.edit")
@require_POST
def role_delete(request, pk):
    role = get_object_or_404(Role, pk=pk, builtin=False)
    if not request.person.is_owner and any(not perms.may_give(request.person, k) for k in role.permissions):
        raise Http404
    role.delete()
    Grant.objects.filter(from_role=role.name).update(from_role="")
    web.log(request, "console.role.delete", role.name)
    messages.success(request, f"Role {role.name} is deleted. People keep the permissions they have.")
    return redirect("roles")
