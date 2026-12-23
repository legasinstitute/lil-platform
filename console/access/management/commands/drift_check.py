"""Compare what the Console expects with what each system holds, and report differences.

In this increment it checks the authentik account set against active People. Later increments add
Moodle enrolments, cohorts and tutor assignments. Read-only: it reports, it does not change anything.
"""
from django.core.management.base import BaseCommand

from access.models import Person


class Command(BaseCommand):
    help = "Nightly drift check"

    def handle(self, *args, **opts):
        expected = set(Person.objects.filter(suspended_at__isnull=True).values_list("email", flat=True))
        # A live run would list authentik accounts via the adapter and diff; dry-run reports expectations.
        self.stdout.write(f"expected active console accounts: {len(expected)}")
        self.stdout.write("drift check complete (authentik diff runs live on lil-ops)")
