"""Portal signals: auto-enrol a learner in Moodle when they start a course (ADR 0004)."""
from __future__ import annotations

from django.conf import settings
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from . import moodle
from .models import Enrolment


@receiver(post_save, sender=Enrolment)
def enrol_in_moodle(sender, instance, created, **kwargs):
    if not created or not getattr(settings, "MOODLE_AUTOENROL", False) or not moodle.enabled():
        return
    email = instance.student.user.email if instance.student.user_id else ""
    course = instance.course_id
    # After the enrolment row commits, so a rolled-back transaction never triggers a Moodle enrol.
    transaction.on_commit(lambda: moodle.enrol(email, course))
