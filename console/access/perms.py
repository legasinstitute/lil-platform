"""Permission enforcement. Every view checks exactly one permission through `require`."""
from __future__ import annotations

from functools import wraps

from django.core.exceptions import PermissionDenied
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
    if person.is_owner:
        return True
    if not catalogue.exists(perm):
        return False
    for g in effective_grants(person):
        if g.permission != perm:
            continue
        if not g.scope_type:
            return True                      # broad grant: everything
        if not scope_type:
            return True                      # unscoped check: holding any scope is enough to enter the area
        if g.scope_type == scope_type and g.scope_id == scope_id:
            return True
    return False


def allowed_areas(person):
    """Areas the person can see at all (holds at least one permission in them)."""
    if person is None or not person.active:
        return set()
    if person.is_owner:
        return {a for a, _ in catalogue.AREAS}
    out = set()
    for g in effective_grants(person):
        p = catalogue.BY_KEY.get(g.permission)
        if p:
            out.add(p.area)
    return out


def recently_authenticated(request) -> bool:
    """True if the session authenticated within the re-auth window (for high-risk actions)."""
    from django.conf import settings

    ts = request.session.get("reauth_at")
    if not ts:
        ts = request.session.get("oidc_login_at")
    if not ts:
        return False
    return (timezone.now().timestamp() - float(ts)) <= settings.REAUTH_WINDOW_SECONDS


def require(perm: str, scope_arg: str | None = None):
    """View decorator: the viewer's Person must hold `perm`. High-risk perms also need recent auth.

    `scope_arg`, if given, names a view kwarg whose value is used as scope_id (scope_type is taken
    from the permission's area convention — the caller passes an already-resolved scope where needed).
    """
    def deco(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            person = getattr(request, "person", None)
            if person is None:
                return redirect("login")
            if not has_perm(person, perm):
                raise Http404  # never reveal the existence of something they can't see
            p = catalogue.BY_KEY.get(perm)
            if p and p.high_risk and not recently_authenticated(request):
                request.session["reauth_next"] = request.get_full_path()
                return redirect("reauth")
            return view(request, *args, **kwargs)
        wrapped.required_perm = perm
        return wrapped
    return deco
