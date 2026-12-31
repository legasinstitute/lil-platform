"""Sign-in accounts that still have to be deleted. `lil-forget-accounts` on the learning server asks for the list,
deletes each account in authentik and reports it back here. The address is then cleared."""
from django.core.management.base import BaseCommand
from django.utils import timezone

from students.models import AccountRemoval


class Command(BaseCommand):
    help = "List the sign-in accounts to delete, or mark one as deleted"

    def add_arguments(self, parser):
        parser.add_argument("--done", default="")

    def handle(self, *args, **opts):
        waiting = AccountRemoval.objects.filter(done_at__isnull=True)
        if opts["done"]:
            n = waiting.filter(email__iexact=opts["done"]).update(done_at=timezone.now(), email="")
            self.stdout.write(f"{n} marked as deleted")
            return
        for email in waiting.values_list("email", flat=True):
            self.stdout.write(email)
