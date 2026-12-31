"""Permission enforcement. Every view checks exactly one permission through `require`."""
from __future__ import annotations

from functools import wraps

from django.http import Http404
from django.shortcuts import redirect
from django.utils import timezone

from . import catalogue


def effective_grants(person):
    """Active (non-expired) grants for a person."""
    now = timezone.now()
    return [g for g in person.grants.all() if g.expires_at is None or g.expires_at > now]


def has_perm(person, perm: str, scope_type: str = "", scope_id: str = "") -> bool:
    """True if the person holds `perm`, optionally within a scope.

    Owners hold everything. A broad grant (no scope) satisfies any scoped check. A scoped grant
    satisfies a check for that exact scope, or an unscoped check (they clearly have the area).
    """
    if person is None or not person.active:
        return False
    if not catalogue.exists(perm):
        return False
    if person.is_owner:
        return True
    for g in effective_grants(person):
        if g.permission != perm:
            continue
        if g.scope_type and not catalogue.BY_KEY[perm].scopable:
            continue                         # a limit that the page cannot keep must not open the page
        if not g.scope_type:
            return True                      # broad grant: everything
        if not scope_type:
            return True                      # unscoped check: holding any scope is enough to enter the area
        if g.scope_type == scope_type and g.scope_id == scope_id:
            return True
    return False


def courses_for(person, perm: str):
    """None when the person holds `perm` everywhere, or the set of course ids it is limited to."""
    if has_perm(person, perm) and (person.is_owner or any(g.permission == perm and not g.scope_type for g in effective_grants(person))):
        return None
    if person is None or not person.active:
        return set()
    from . import academics
    out = set()
    for g in effective_grants(person):
        if g.permission != perm:
            continue
        if g.scope_type == "course":
            out.add(g.scope_id)
        elif g.scope_type == "path":
            out |= set(academics.path_courses(g.scope_id))
    return out


def may_give(person, perm: str, scope_type: str = "", scope_id: str = "") -> bool:
    """True if this person may give `perm` to someone. Only an Owner gives Owner; everyone else can only pass on
    what they hold, at the same reach or less. Without this, "grant permissions" would mean "take any permission"."""
    if person is None or not person.active:
        return False
    if person.is_owner:
        return True
    if perm == "people.grant_owner":
        return False
    if perm.startswith("workspace."):  # held by vendors and partners; whoever looks after those organisations gives it
        return has_perm(person, "suppliers.manage") or has_perm(person, "partners.manage")
    return any(g.permission == perm and (not g.scope_type or (g.scope_type, g.scope_id) == (scope_type, scope_id))
               for g in effective_grants(person))


def may_give_some(person, perm: str) -> bool:
    """May this person give `perm` at least for one course or path?"""
    return may_give(person, perm) or (perm != "people.grant_owner" and has_perm(person, perm))


def paths_for(person, perm: str):
    """The paths a limited permission names itself (its courses are in courses_for)."""
    return {g.scope_id for g in effective_grants(person) if g.permission == perm and g.scope_type == "path"} if person and person.active else set()


def audience_ok(person, perm: str, scope: str, scope_id: str) -> bool:
    """May this person use `perm` for this audience? A person limited to some courses cannot write to everyone."""
    allowed = courses_for(person, perm)
    if allowed is None:
        return True
    return (scope == "course" and scope_id in allowed) or (scope == "path" and scope_id in paths_for(person, perm))


def may_handle(person, target) -> bool:
    """May this person change, suspend or remove `target`? Never an Owner (unless Owner), and never somebody who holds more."""
    if person is None or not person.active:
        return False
    if person.is_owner:
        return True
    if target.is_owner or target.pk == person.pk:
        return False
    return all(may_give(person, g.permission, g.scope_type, g.scope_id) for g in effective_grants(target) if catalogue.exists(g.permission))


def recently_authenticated(request) -> bool:
    """True if the person used their passkey or authenticator app within the window that risky actions need."""
    from django.conf import settings

    ts = request.session.get("mfa_at")
    if not ts and not settings.REQUIRE_MFA:  # local development without a second factor
        ts = request.session.get("reauth_at") or request.session.get("oidc_login_at")
    return bool(ts) and (timezone.now().timestamp() - float(ts)) <= settings.REAUTH_WINDOW_SECONDS


def _page_before(request) -> str:
    """The Console page a form was sent from, as a path on this site only."""
    from urllib.parse import urlsplit
    u = urlsplit(request.headers.get("Referer", ""))
    return u.path if u.netloc == request.get_host() and u.path.startswith("/") and not u.path.startswith("//") else "/"


def require(perm: str, also: str = ""):
    """View decorator: the viewer's Person must hold `perm` (or `also`, when a page serves both). High-risk permissions
    also need the passkey or app within the last ten minutes."""
    def deco(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            person = getattr(request, "person", None)
            if person is None:
                return redirect("login")
            held = perm if has_perm(person, perm) else also
            if not has_perm(person, held):
                raise Http404  # never reveal the existence of something they can't see
            if catalogue.BY_KEY[held].high_risk and not recently_authenticated(request):
                from . import security
                security.remember(request, _page_before(request))
                return redirect("reauth")
            return view(request, *args, **kwargs)
        wrapped.required_perm = perm
        return wrapped
    return deco
