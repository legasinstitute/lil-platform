"""Seed the built-in role catalogue and the Owners (idempotent). Run on deploy."""
from django.core.management.base import BaseCommand

from access import catalogue
from access.models import Person, Role


# The one bootstrap Owner. Every other person is added from inside the Console by an Owner.
OWNERS = [("Legas Institute", "legasinstitute@gmail.com")]
# Accounts an earlier seed created automatically; removed while still untouched (no login, no grants).
LEGACY_SEED = ["alfred@legasinstitute.com", "fredo@legasinstitute.com"]


class Command(BaseCommand):
    help = "Seed built-in roles and Owners"

    def handle(self, *args, **opts):
        for name, keys in catalogue.ROLE_TEMPLATES.items():
            role, _ = Role.objects.get_or_create(name=name, defaults={"builtin": True})
            role.builtin = True
            role.permissions = keys
            role.description = f"Built-in role: {name}"
            role.save()
        self.stdout.write(f"roles: {Role.objects.count()}")
        for name, email in OWNERS:
            p, _ = Person.objects.get_or_create(email=email, defaults={"name": name})
            if not p.is_owner:
                p.is_owner = True
                p.save(update_fields=["is_owner"])
        # Remove the old auto-seeded accounts only while pristine (never logged in, no grants).
        for email in LEGACY_SEED:
            Person.objects.filter(email=email, user__isnull=True, grants__isnull=True).delete()
        self.stdout.write(f"owners: {Person.objects.filter(is_owner=True).count()}")
