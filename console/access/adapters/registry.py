"""Which adapter serves which target system, and how they're configured from the environment."""
from __future__ import annotations

from django.conf import settings

from .authentik import AuthentikAdapter
from .base import Adapter
from .cloudflare import CloudflareAccessAdapter
from .moodle import MoodleAdapter
from .portal import PortalAdapter


class NullAdapter(Adapter):
    """For target_system == 'console': changes that live only in the Console's own database."""

    system = "console"

    def apply(self, change):
        return {"local": True}


def adapter_for(system: str) -> Adapter:
    dry = settings.ADAPTERS_DRY_RUN
    if system == "authentik":
        return AuthentikAdapter(dry_run=dry, config={
            "url": settings.AUTHENTIK_API_URL, "token": settings.AUTHENTIK_API_TOKEN})
    if system == "cloudflare":
        return CloudflareAccessAdapter(dry_run=dry or not settings.CF_API_TOKEN, config={
            "token": settings.CF_API_TOKEN, "account_id": settings.CF_ACCOUNT_ID,
            "app_id": settings.CF_ACCESS_APP_ID, "policy_id": settings.CF_ACCESS_POLICY_ID})
    if system == "portal":
        from django.conf import settings as _s
        return PortalAdapter(dry_run=dry or not _s.PORTAL_INTERNAL_KEY)
    if system == "moodle":
        return MoodleAdapter(dry_run=dry or not settings.MOODLE_WS_TOKEN, config={
            "url": settings.MOODLE_WS_URL, "token": settings.MOODLE_WS_TOKEN})
    if system in ("console", "zulip", "gatus"):
        # console: Console-local only. zulip: the community platform isn't deployed yet.
        # gatus: the status monitor is config-file driven (no runtime write API). All no-ops here;
        # give them a real adapter when a live backend with a write API exists.
        return NullAdapter(dry_run=dry)
    return NullAdapter(dry_run=dry)
