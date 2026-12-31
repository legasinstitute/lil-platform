"""The Console's settings. Each one is used by the code named beside it; there are no free-form settings."""
from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from .models import ConsoleSetting


@dataclass(frozen=True)
class Option:
    key: str
    label: str
    help: str
    default: str
    kind: str = "text"
    lo: int = 0
    hi: int = 0


OPTIONS = [
    # used by sync.invitation and the "no access" page
    Option("support_email", "Help address", "Shown in invitations and on the page that people without access see.", "legasinstitute@gmail.com", "email"),
    # used by orgs.partner_totals
    Option("totals_min", "Smallest group a partner may see", "A partner sees no figures for fewer learners than this, because a total for two people says something about each of them.", "5", "number", 3, 100),
    # used by people._form
    Option("access_days", "Usual length of access for vendors and partners, in days", "Fills in the last day when you add a vendor, partner or auditor. 0 means no last day.", "365", "number", 0, 3650),
]
BY_KEY = {o.key: o for o in OPTIONS}


def get(key: str) -> str:
    row = ConsoleSetting.objects.filter(key=key).first()
    return row.value if row and row.value else BY_KEY[key].default


def number(key: str) -> int:
    return int(get(key))


def problem(option: Option, value: str) -> str:
    if option.kind == "email":
        try:
            validate_email(value)
        except ValidationError:
            return f"{option.label}: enter a valid email address."
    if option.kind == "number" and not (value.isascii() and value.isdigit() and option.lo <= int(value) <= option.hi):
        return f"{option.label}: give a number from {option.lo} to {option.hi}."
    return ""
