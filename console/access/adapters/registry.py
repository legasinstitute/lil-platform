"""Which adapter serves which target system, and how they're configured from the environment."""
from __future__ import annotations

from django.conf import settings

from .. import portal_client
from .authentik import AuthentikAdapter
from .base import Adapter, NotConnected
from .cloudflare import CloudflareAccessAdapter
from .moodle import MoodleAdapter
from .portal import PortalAdapter


class NullAdapter(Adapter):
    """For target_system == 'console': changes that live only in the Console's own database."""

    system = "console"

    def apply(self, change):
        return {"local": True}


def adapter_for(system: str) -> Adapter:
    """Dry run is for tests and local work only. In production a system without its key is NotConnected, which
    fails with the reason: the Console must never say "saved" for something that did not happen."""
    dry = settings.ADAPTERS_DRY_RUN
    if system == "authentik":
        if not dry and not (settings.AUTHENTIK_API_URL and settings.AUTHENTIK_API_TOKEN):
            return NotConnected("Sign-in (authentik)", "AUTHENTIK_API_TOKEN")
        return AuthentikAdapter(dry_run=dry, config={
            "url": settings.AUTHENTIK_API_URL, "token": settings.AUTHENTIK_API_TOKEN})
    if system == "cloudflare":
        if not dry and not settings.CF_API_TOKEN:
            return NotConnected("Cloudflare Access", "CF_API_TOKEN")
        return CloudflareAccessAdapter(dry_run=dry, config={
            "token": settings.CF_API_TOKEN, "account_id": settings.CF_ACCOUNT_ID,
            "app_id": settings.CF_ACCESS_APP_ID, "policy_id": settings.CF_ACCESS_POLICY_ID})
    if system == "portal":
        if not dry and not portal_client.configured():
            return NotConnected("The learning system", "PORTAL_INTERNAL_KEY")
        return PortalAdapter(dry_run=dry)
    if system == "moodle":
        if not dry and not settings.MOODLE_WS_TOKEN:
            return NotConnected("Moodle", "MOODLE_WS_TOKEN")
        return MoodleAdapter(dry_run=dry, config={
            "url": settings.MOODLE_WS_URL, "token": settings.MOODLE_WS_TOKEN})
    # console: changes in the Console's own database. zulip and gatus have no write API here yet.
    return NullAdapter(dry_run=dry)
