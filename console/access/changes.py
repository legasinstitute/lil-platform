"""The change pipeline: apply immediately, confirm, and say so when it did not happen.

Every mutating Console action goes through `apply_change`, which records a ChangeRecord, drives the
target system's adapter, and audits the result. Nothing is reported done unless the adapter confirmed.
"""
from __future__ import annotations

import logging

from django.utils import timezone

from . import audit
from .adapters.registry import adapter_for
from .adapters.base import AdapterError, AdapterRefused
from .models import ChangeRecord

log = logging.getLogger("access.changes")


def apply_change(actor_email, area, action, target_system, target="", before=None, after=None,
                 ip=None) -> ChangeRecord:
    """Create and apply a change. The person who made it sees the result at once."""
    cr = ChangeRecord.objects.create(
        actor_email=actor_email, area=area, action=action, target_system=target_system,
        target=target[:200], before=before or {}, after=after or {},
    )
    _run(cr, ip)
    return cr


def _run(cr: ChangeRecord, ip=None):
    """Drive the adapter, with one retry on failure. Updates status in place."""
    adapter = adapter_for(cr.target_system)
    for attempt in (1, 2):
        cr.attempts = attempt
        try:
            result = adapter.apply(cr)
            cr.status = "applied"
            cr.applied_at = timezone.now()
            cr.error = ""
            cr.after = {**cr.after, "_result": result}
            cr.save(update_fields=["status", "applied_at", "error", "after", "attempts"])
            audit.record(cr.actor_email, f"{cr.area}.{cr.action}", cr.target,
                         {"system": cr.target_system, "attempt": attempt}, ip)
            return cr
        except AdapterError as e:
            cr.status = "failed"
            cr.error = str(e)[:500]
            cr.save(update_fields=["status", "error", "attempts"])
            if isinstance(e, AdapterRefused):
                break
        except Exception as e:  # noqa: BLE001 - a fault in one system must not break the page or lose the record
            log.exception("change %s %s.%s failed", cr.pk, cr.area, cr.action)
            cr.status = "failed"
            cr.error = f"unexpected fault: {type(e).__name__}"
            cr.save(update_fields=["status", "error", "attempts"])
            break
    audit.record(cr.actor_email, f"{cr.area}.{cr.action}.failed", cr.target,
                 {"system": cr.target_system, "error": cr.error}, ip)
    return cr
