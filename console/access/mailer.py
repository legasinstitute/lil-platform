"""Emails go into the Mail table first. `send_due` sends them: right away, and every minute until they are out."""
import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMessage
from django.db import transaction
from django.utils import timezone

from .models import Mail, Person

log = logging.getLogger("access.mailer")
MAX_ATTEMPTS = 12


def queue(to: str, subject: str, body: str) -> Mail:
    return Mail.objects.create(to=to, subject=subject[:200], body=body + "\n\nLegas Institute of Learning")


def tell_owners(subject: str, body: str):
    for email in Person.objects.filter(is_owner=True, suspended_at__isnull=True).values_list("email", flat=True):
        queue(email, subject, body)


def send_due(limit: int = 20) -> int:
    sent = 0
    if not settings.EMAIL_READY:
        return 0
    for pk in list(Mail.objects.filter(sent_at__isnull=True, attempts__lt=MAX_ATTEMPTS, next_try_at__lte=timezone.now()).values_list("pk", flat=True)[:limit]):
        with transaction.atomic():
            m = Mail.objects.select_for_update(skip_locked=True).filter(pk=pk, sent_at__isnull=True).first()
            if not m:
                continue  # another worker has it
            m.attempts += 1
            try:
                EmailMessage(m.subject, m.body, settings.DEFAULT_FROM_EMAIL, [m.to]).send()
                m.sent_at, m.error = timezone.now(), ""
                sent += 1
            except Exception as exc:  # noqa: BLE001 - any mail fault is kept and tried again
                log.warning("mail %s failed: %s", m.pk, type(exc).__name__)
                m.error = f"{type(exc).__name__}: {exc}"[:300]
                m.next_try_at = timezone.now() + timedelta(minutes=min(2 ** m.attempts, 240))
            m.save()
    Mail.objects.filter(sent_at__lt=timezone.now() - timedelta(days=30)).delete()
    return sent


def waiting() -> int:
    return Mail.objects.filter(sent_at__isnull=True).count()
