"""Apply scheduled changes whose time has come. Run every minute by cron on lil-ops."""
from django.core.management.base import BaseCommand

from access import changes


class Command(BaseCommand):
    help = "Apply due scheduled changes"

    def handle(self, *args, **opts):
        done = changes.run_due_scheduled()
        self.stdout.write(f"processed {len(done)} scheduled change(s)")
