"""Keeps every system in step with the Console, by itself.

It runs right after a change to people (`people_changed`) and every minute from cron (`manage.py sync`). Each step compares
what a system holds with what the Console says and corrects the difference, so a system that was away catches up without
anybody pressing a button. The result of each step is in SyncState and on the Sync page.
"""
from __future__ import annotations

import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from . import audit, catalogue, mailer, options, perms, portal_client
from .adapters import registry
from .adapters.base import AdapterError
from .models import Mail, Person, SyncState

log = logging.getLogger("access.sync")
SYSTEM = "system"
LABELS = {"cloudflare": "Cloudflare: who may open the Console", "learning": "Learning system link", "tutors": "Tutors on the learning site",
          "email": "Emails from the Console", "nightly": "Nightly full check"}


def _note(system, ok, detail, changed=False):
    now = timezone.now()
    SyncState.objects.update_or_create(system=system, defaults={"ok": ok, "detail": detail[:500], "at": now, **({"changed_at": now} if changed else {})})


def _step(system, work):
    """Run one step and record how it went. One system that fails never stops the others."""
    try:
        with transaction.atomic():
            SyncState.objects.get_or_create(system=system)
            SyncState.objects.select_for_update().get(system=system)  # one at a time for each system
            ok, detail, changed = work()
    except (AdapterError, portal_client.PortalUnavailable) as exc:
        ok, detail, changed = False, str(exc), False
    except Exception as exc:  # noqa: BLE001
        log.exception("sync step %s failed", system)
        ok, detail, changed = False, f"unexpected fault: {type(exc).__name__}", False
    _note(system, ok, detail, changed)
    return ok


# ---------- who may open the Console ----------
def active_people():
    return [p for p in Person.objects.filter(suspended_at__isnull=True) if p.active]


def _cloudflare():
    if settings.ADAPTERS_DRY_RUN:
        Person.objects.update(door_open=True)
        return True, "rehearsal", False
    link = registry.cloudflare()
    if link is None:
        return False, "The Cloudflare token is not set yet, so new people cannot get past Cloudflare.", False
    wanted = {p.email.lower() for p in active_people()}
    if not any(p.is_owner for p in active_people()):
        raise AdapterError("there is no active Owner, so the list was left as it is")
    added, gone = link.reconcile(wanted)
    for p in Person.objects.all():
        is_in = p.email.lower() in wanted
        if p.door_open != is_in:
            Person.objects.filter(pk=p.pk).update(door_open=is_in)
    if added or gone:
        audit.record(SYSTEM, "sync.cloudflare", "", {"added": sorted(added), "taken off": sorted(gone)})
    return True, f"{len(wanted)} {'person' if len(wanted) == 1 else 'people'} may open the Console.", bool(added or gone)


def invitation(p) -> str:
    keys = catalogue.ALL_KEYS if p.is_owner else sorted({g.permission for g in perms.effective_grants(p)}, key=catalogue.ALL_KEYS.index)
    can = "everything (you are an Owner)" if p.is_owner else "\n".join(f"- {catalogue.BY_KEY[k].label}" for k in keys) or "nothing yet; your permissions follow"
    last = f"\nYour last day of access is {timezone.localtime(p.ends_at):%d %B %Y}.\n" if p.ends_at else ""
    note = f"\n{p.invite_note}\n" if p.invite_note else ""
    return (f"Hello {p.name},\n\nYou can now use the LIL Console, the private workspace of the Legas Institute of Learning.\n{note}\n"
            f"How to sign in:\n1. Open {settings.CONSOLE_URL}\n2. Type this email address. You get a code by email. Enter it.\n"
            "3. The first time, set up a passkey (your phone or computer unlock) or an authenticator app. You need it each time you sign in.\n\n"
            f"What you can do:\n{can}\n{last}\nQuestions? Write to {options.get('support_email')}.")


def _invitations():
    for p in Person.objects.filter(invite_wanted=True, door_open=True):
        if p.active:
            mailer.queue(p.email, "Your access to the LIL Console", invitation(p))
            Person.objects.filter(pk=p.pk).update(invite_wanted=False, invite_sent_at=timezone.now())
            audit.record(SYSTEM, "people.invitation", p.email)


# ---------- tutors ----------
def _covers(p) -> set[str]:
    """What a tutor covers: the courses and paths that their marking is limited to."""
    if p.kind != "tutor" or not p.active:
        return set()
    return {f"{g.scope_type}:{g.scope_id}" for g in perms.effective_grants(p) if g.permission == "learners.edit" and g.scope_type in ("course", "path")}


def _tutors():
    people = [p for p in Person.objects.all() if p.kind == "tutor" or p.covers_synced]
    if settings.ADAPTERS_DRY_RUN and not portal_client.configured():
        return True, "rehearsal", False
    there = {t["email"].lower(): t for t in portal_client.tutors(include_inactive=True).get("tutors", []) if t.get("email")}
    fixed = []
    for p in people:
        want, had, t = _covers(p), set(p.covers_synced), there.get(p.email.lower())
        teaching = p.kind == "tutor" and p.active and perms.has_perm(p, "learners.edit")
        if teaching and (t is None or not t["active"]):
            portal_client.tutor_save({**({"id": t["id"]} if t else {}), "name": t["name"] if t else p.name, "email": p.email, "active": True, "by": SYSTEM})
            fixed.append(p.name)
            t = next((x for x in portal_client.tutors(include_inactive=True).get("tutors", []) if x["email"].lower() == p.email.lower()), None)
        if t is None:
            continue
        have = {f"{c['scope']}:{c['scope_id']}": c["id"] for c in t["covers"]}
        for key in sorted(want - set(have)):
            scope, sid = key.split(":", 1)
            portal_client.tutor_assign({"tutor_id": t["id"], "scope": scope, "scope_id": sid, "guide_kind": "", "guide_url": "", "by": SYSTEM})
            fixed.append(f"{p.name} {key}")
        for key in sorted((had - want) & set(have)):  # only what sync gave; what somebody set by hand stays
            portal_client.tutor_unassign(have[key])
            fixed.append(f"{p.name} no longer {key}")
        if had and not teaching and t["active"]:
            portal_client.tutor_save({"id": t["id"], "name": t["name"], "email": p.email, "active": False, "by": SYSTEM})
            fixed.append(f"{p.name} no longer listed")
        if had != want:
            Person.objects.filter(pk=p.pk).update(covers_synced=sorted(want))
    if fixed:
        audit.record(SYSTEM, "sync.tutors", "", {"changed": fixed[:50]})
    n = sum(1 for p in people if p.kind == "tutor" and p.active)
    return True, f"{n} tutor{'' if n == 1 else 's'} in step.", bool(fixed)


def retire_tutor(p):
    """Before a tutor is removed from the Console: take back what sync gave them on the learning site."""
    if not p.covers_synced and p.kind != "tutor":
        return ""
    try:
        t = next((x for x in portal_client.tutors(include_inactive=True).get("tutors", []) if (x.get("email") or "").lower() == p.email.lower()), None)
        for c in (t or {}).get("covers", []):
            if f"{c['scope']}:{c['scope_id']}" in p.covers_synced:
                portal_client.tutor_unassign(c["id"])
        if t and t["active"]:
            portal_client.tutor_save({"id": t["id"], "name": t["name"], "email": p.email, "active": False, "by": SYSTEM})
    except portal_client.PortalUnavailable as exc:
        return "" if settings.ADAPTERS_DRY_RUN else str(exc)
    return ""


# ---------- the rest ----------
def _learning():
    if settings.ADAPTERS_DRY_RUN and not portal_client.configured():
        return True, "rehearsal", False
    o = portal_client.overview()
    return True, f"Answers with live figures ({o.get('learners', 0)} learners).", False


def _email():
    if not settings.EMAIL_READY:
        return False, "The email account is not set, so invitations cannot go out.", False
    sent = mailer.send_due()
    stuck = Mail.objects.filter(sent_at__isnull=True, attempts__gte=3).order_by("-created_at").first()
    if stuck:
        return False, f"{mailer.waiting()} not sent yet. Last answer of the mail server: {stuck.error}", bool(sent)
    n = mailer.waiting()
    return True, f"{n} on the way." if n else "All sent.", bool(sent)


def people_changed():
    """Right after a change to people. Returns True when Cloudflare is in step too."""
    door = _step("cloudflare", _cloudflare)
    _invitations()
    _step("tutors", _tutors)
    _step("email", _email)
    return door


def run():
    _step("learning", _learning)
    people_changed()
    return {s.system: s.ok for s in SyncState.objects.exclude(system="nightly")}


def nightly():
    """Compare everything once more, check the audit log from its first entry, and email the Owners when something is wrong."""
    run()
    wrong = [f"{LABELS.get(s.system, s.system)}: {s.detail}" for s in SyncState.objects.filter(ok=False).exclude(system="nightly")]
    ok, bad = audit.verify_chain()
    if not ok:
        wrong.append(f"Audit log: entry {bad} was changed after it was written.")
    lost = Person.objects.filter(invite_wanted=True, created_at__lt=timezone.now() - timedelta(hours=24))
    wrong += [f"{p.name} was added more than a day ago and still cannot sign in." for p in lost if p.active]
    before = SyncState.objects.filter(system="nightly").first()
    detail = " ".join(wrong) or "Everything agrees, and the audit log is intact."
    if wrong and not (before and not before.ok and before.detail == detail[:500]):  # the same problem is not sent every night
        mailer.tell_owners("LIL Console: the nightly check found something", "The nightly check found:\n\n" + "\n".join(f"- {w}" for w in wrong)
                           + f"\n\nThe Console keeps trying by itself. Details: {settings.CONSOLE_URL}/sync/")
        mailer.send_due()
    _note("nightly", not wrong, detail)
    return wrong
