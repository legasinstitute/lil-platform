"""The append-only, hash-chained audit log."""
from __future__ import annotations

from django.db import transaction

from .models import AuditEntry


def record(actor_email: str, action: str, target: str = "", detail: dict | None = None, ip=None) -> AuditEntry:
    """Append an entry, chaining it to the previous one. Serialised so the chain stays linear."""
    with transaction.atomic():
        prev = AuditEntry.objects.select_for_update().order_by("-seq").first()
        entry = AuditEntry(actor_email=actor_email, action=action, target=target,
                           detail=detail or {}, ip=ip, prev_hash=prev.entry_hash if prev else "")
        entry.entry_hash = entry.compute_hash()
        entry.save()
    return entry


def verify_chain(limit: int | None = None):
    """Walk the chain oldest-first and return (ok, first_bad_seq). ok is True when intact."""
    qs = AuditEntry.objects.order_by("seq")
    if limit:
        qs = qs[:limit]
    prev_hash = ""
    for e in qs:
        if e.prev_hash != prev_hash:
            return False, e.seq
        if e.entry_hash != e.compute_hash():
            return False, e.seq
        prev_hash = e.entry_hash
    return True, None


def verify_recent(n: int = 500):
    """The same check for the newest entries only: quick enough for a page. The whole log is checked every night."""
    entries = list(AuditEntry.objects.order_by("-seq")[:n + 1])
    for newer, older in zip(entries, entries[1:]):
        if newer.prev_hash != older.entry_hash:
            return False, newer.seq
    bad = next((e.seq for e in entries if e.entry_hash != e.compute_hash()), None)
    return bad is None, bad
