"""Seed the built-in role catalogue and the Owners (idempotent). Run on deploy."""
from django.core.management.base import BaseCommand

from access import catalogue
from access.models import Person, Role


OWNERS = [("Alfred Semion Bockarie", "alfred@legasinstitute.com"),
          ("Fredo Legas", "fredo@legasinstitute.com"),
          ("Legas Institute", "legasinstitute@gmail.com")]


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
        self.stdout.write(f"owners: {Person.objects.filter(is_owner=True).count()}")
