"""For an Owner who lost every passkey, app and recovery code: run on lil-ops, then set up again at the next sign-in."""
from django.core.management.base import BaseCommand, CommandError

from access import audit, security
from access.models import Person


class Command(BaseCommand):
    help = "Remove a person's passkeys, app and recovery codes"

    def add_arguments(self, parser):
        parser.add_argument("email")

    def handle(self, *args, **opts):
        p = Person.objects.filter(email__iexact=opts["email"]).first()
        if not p:
            raise CommandError("There is no such person.")
        security.reset(p)
        security.tell(p, "your passkeys were reset on the server")
        audit.record("server", "people.reset_mfa", p.email)
        self.stdout.write(f"{p.email} sets up a passkey at the next sign-in")
