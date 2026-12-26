"""Email to many learners: queue first, send in small steps.

A broadcast to thousands of people cannot be sent inside one web request, and the mail plan has a daily limit.
"""
from __future__ import annotations

import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
from django.utils import timezone

from .models import OutboxEmail

log = logging.getLogger("students.outbox")
MAX_ATTEMPTS = 5
KEEP_DAYS = 30


def queue(prefix: str, subject: str, body: str, emails) -> int:
    """Queue one message for each address. A message with the same prefix and address is never queued twice."""
    before = OutboxEmail.objects.filter(key__startswith=prefix + ":").count()
    OutboxEmail.objects.bulk_create(
        [OutboxEmail(key=f"{prefix}:{e.lower()}", to=e, subject=" ".join(subject.split())[:200], body=body) for e in emails if e],
        ignore_conflicts=True, batch_size=500)
    return OutboxEmail.objects.filter(key__startswith=prefix + ":").count() - before


def progress(prefix: str) -> dict:
    rows = OutboxEmail.objects.filter(key__startswith=prefix + ":")
    waiting = rows.filter(sent_at__isnull=True, attempts__lt=MAX_ATTEMPTS).count()
    return {"waiting": waiting, "failed": rows.filter(sent_at__isnull=True, attempts__gte=MAX_ATTEMPTS).count()}


def send(limit: int | None = None) -> dict:
    """Send what waits, up to `limit` now and MAIL_DAILY_LIMIT in 24 hours. Safe to run twice at once."""
    now = timezone.now()
    today = OutboxEmail.objects.filter(sent_at__gte=now - timedelta(hours=24)).count()
    room = max(0, min(limit or settings.MAIL_PER_RUN, settings.MAIL_DAILY_LIMIT - today))
    sent = failed = 0
    OutboxEmail.objects.filter(sent_at__lt=now - timedelta(days=KEEP_DAYS)).delete()
    if not room or not OutboxEmail.objects.filter(sent_at__isnull=True, attempts__lt=MAX_ATTEMPTS).exists():
        return {"sent": 0, "failed": 0, "room": room}
    conn = get_connection()
    try:
        conn.open()
    except Exception as exc:  # noqa: BLE001 - the server is down: try again next minute, without using up an attempt
        log.error("outbox: cannot reach the mail server: %s: %s", type(exc).__name__, exc)
        return {"sent": 0, "failed": 0, "room": room}
    for _ in range(room):
        with transaction.atomic():
            m = OutboxEmail.objects.select_for_update(skip_locked=True).filter(
                sent_at__isnull=True, attempts__lt=MAX_ATTEMPTS).order_by("attempts", "pk").first()
            if not m:
                break
            m.attempts += 1
            try:
                EmailMessage(m.subject, m.body, settings.DEFAULT_FROM_EMAIL, [m.to], connection=conn).send()
                m.sent_at, m.error = timezone.now(), ""
                sent += 1
            except Exception as exc:  # noqa: BLE001 - any mail fault is recorded and tried again on the next run
                m.error = f"{type(exc).__name__}: {exc}"[:300]
                failed += 1
            m.save(update_fields=["attempts", "sent_at", "error"])
        if failed >= 3 and not sent:
            log.error("outbox: the mail server refuses messages: %s", m.error)
            break
    conn.close()
    return {"sent": sent, "failed": failed, "room": room}
