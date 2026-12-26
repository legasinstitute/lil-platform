"""The change pipeline: apply immediately, confirm, retry once, and queue anything unresolved.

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
                 ip=None, scheduled_for=None) -> ChangeRecord:
    """Create and apply a change. If `scheduled_for` is in the future, queue it instead."""
    cr = ChangeRecord.objects.create(
        actor_email=actor_email, area=area, action=action, target_system=target_system,
        target=target[:200], before=before or {}, after=after or {},
        scheduled_for=scheduled_for,
        status="scheduled" if (scheduled_for and scheduled_for > timezone.now()) else "pending",
    )
    if cr.status == "scheduled":
        audit.record(actor_email, f"{area}.{action}.scheduled", target,
                     {"for": scheduled_for.isoformat()}, ip)
        return cr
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


def retry(cr: ChangeRecord, ip=None):
    """Retry a failed/pending change from the action queue."""
    cr.status = "pending"
    cr.save(update_fields=["status"])
    return _run(cr, ip)


def discard(cr: ChangeRecord, actor_email: str, ip=None):
    """Take a change that will not be made out of the queue. The record stays."""
    cr.status = "discarded"
    cr.save(update_fields=["status"])
    audit.record(actor_email, f"{cr.area}.{cr.action}.dropped", cr.target, {"system": cr.target_system, "error": cr.error}, ip)


def run_due_scheduled(now=None):
    """Apply every scheduled change whose time has come. Returns the list processed."""
    now = now or timezone.now()
    due = list(ChangeRecord.objects.filter(status="scheduled", scheduled_for__lte=now))
    for cr in due:
        cr.status = "pending"
        cr.save(update_fields=["status"])
        _run(cr)
    return due
