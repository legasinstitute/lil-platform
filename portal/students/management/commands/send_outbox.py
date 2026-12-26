"""Send queued emails. Cron runs this each minute on the learning server."""
from django.core.management.base import BaseCommand

from students import outbox


class Command(BaseCommand):
    help = "Send queued emails within the daily limit"

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=None)

    def handle(self, *args, **opts):
        r = outbox.send(opts["limit"])
        if r["sent"] or r["failed"]:
            self.stdout.write(f"outbox: {r['sent']} sent, {r['failed']} failed")
