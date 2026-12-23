"""Which adapter serves which target system, and how they're configured from the environment."""
from __future__ import annotations

from django.conf import settings

from .authentik import AuthentikAdapter
from .base import Adapter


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
    if system == "console":
        return NullAdapter(dry_run=dry)
    # moodle, portal, zulip, gatus adapters arrive in later increments.
    return NullAdapter(dry_run=dry)
