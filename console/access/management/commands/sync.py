"""Bring every system in step with the Console. Cron on lil-ops runs it every minute, and with --nightly once a night."""
from django.core.management.base import BaseCommand

from access import sync


class Command(BaseCommand):
    help = "Bring every system in step with the Console"

    def add_arguments(self, parser):
        parser.add_argument("--nightly", action="store_true", help="also check everything in full and email the Owners about problems")

    def handle(self, *args, **opts):
        if opts["nightly"]:
            wrong = sync.nightly()
            self.stdout.write("\n".join(wrong) or "all in step")
        else:
            self.stdout.write(" ".join(f"{k}={'ok' if v else 'NOT-OK'}" for k, v in sync.run().items()))
