"""Which adapter serves which target system. Cloudflare is not here: access.sync keeps it in step by itself."""
from django.conf import settings

from .. import portal_client
from .base import Adapter, NotConnected
from .cloudflare import CloudflareAccessAdapter
from .portal import PortalAdapter


def adapter_for(system: str) -> Adapter:
    """Dry run is for tests only. In production a system without its key is NotConnected, which fails with the reason:
    the Console must never say "saved" for something that did not happen."""
    dry = settings.ADAPTERS_DRY_RUN
    if system != "portal":
        return NotConnected(system, "an adapter")
    if not dry and not portal_client.configured():
        return NotConnected("The learning system", "PORTAL_INTERNAL_KEY")
    return PortalAdapter(dry_run=dry)


def cloudflare() -> CloudflareAccessAdapter | None:
    """The link to the Console's allow-list, or None when its key is not set."""
    if not settings.CF_API_TOKEN:
        return None
    return CloudflareAccessAdapter(dry_run=False, config={
        "token": settings.CF_API_TOKEN, "account_id": settings.CF_ACCOUNT_ID,
        "app_id": settings.CF_ACCESS_APP_ID, "policy_id": settings.CF_ACCESS_POLICY_ID})
