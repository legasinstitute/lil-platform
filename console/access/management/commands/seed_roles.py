"""Bring the built-in roles, the first Owner and old data up to this version (safe to run again). Runs at each start."""
from django.core.management.base import BaseCommand

from access import audit, catalogue, options
from access.models import ConsoleSetting, Grant, Person, Role

# The one bootstrap Owner. Every other person is added from inside the Console.
OWNERS = [("Bockarie Alfred Semion", "legasinstitute@gmail.com")]
OLD_OWNER_NAMES = ["Legas Institute"]


def tidy_grants():
    """Rename permissions that got a new name, and take away the ones this version does not have."""
    gone = []
    for g in Grant.objects.all():
        new = catalogue.RENAMED.get(g.permission, g.permission)
        p = catalogue.BY_KEY.get(new)
        if p and new != g.permission and not Grant.objects.filter(person=g.person, permission=new, scope_type=g.scope_type, scope_id=g.scope_id).exists():
            Grant.objects.filter(pk=g.pk).update(permission=new)
        elif not p or new != g.permission or (g.scope_type and (not p.scopable or g.scope_type not in ("path", "course"))):
            gone.append(f"{g.person.email}: {g}")
            g.delete()
    if gone:
        audit.record("system", "people.grant.retired", "", {"removed": gone[:200]})


class Command(BaseCommand):
    help = "Bring built-in roles, Owners and old data up to date"

    def handle(self, *args, **opts):
        tidy_grants()
        Role.objects.filter(name__in=catalogue.RETIRED_ROLES, builtin=True, edited=False).delete()
        for name, keys in catalogue.ROLE_TEMPLATES.items():
            role, _ = Role.objects.get_or_create(name=name, defaults={"builtin": True})
            if not role.edited:  # a role that was changed in the Console stays as it was made there
                role.builtin, role.permissions, role.description = True, keys, catalogue.ROLE_ABOUT[name]
                role.save()
        for role in Role.objects.all():
            keys = [k for k in dict.fromkeys(catalogue.RENAMED.get(k, k) for k in role.permissions) if catalogue.exists(k)]
            if keys != role.permissions:
                Role.objects.filter(pk=role.pk).update(permissions=keys)
        ConsoleSetting.objects.exclude(key__in=options.BY_KEY).delete()
        for name, email in OWNERS:
            p, _ = Person.objects.get_or_create(email=email, defaults={"name": name, "is_owner": True})
            if p.name in OLD_OWNER_NAMES:
                Person.objects.filter(pk=p.pk).update(name=name)
        if not Person.objects.filter(is_owner=True, suspended_at__isnull=True).exists():  # never without an Owner
            Person.objects.filter(email=OWNERS[0][1]).update(is_owner=True, suspended_at=None, ends_at=None)
        self.stdout.write(f"roles: {Role.objects.count()}, owners: {Person.objects.filter(is_owner=True).count()}")
