"""A learner's cohort and its members."""
from __future__ import annotations


def for_student(student):
    """The learner's active cohort, or None. (A learner is normally in at most one active cohort.)"""
    m = student.cohort_memberships.filter(cohort__active=True).select_related("cohort").first()
    return m.cohort if m else None


def all_for_student(student):
    from .models import Cohort

    ids = student.cohort_memberships.values_list("cohort_id", flat=True)
    return list(Cohort.objects.filter(pk__in=ids))


def members(cohort):
    """Cohort-mates as display names only (no contact details leave the portal)."""
    from .models import Student

    ids = cohort.memberships.values_list("student_id", flat=True)
    return [s.display_name for s in Student.objects.filter(pk__in=ids)]
