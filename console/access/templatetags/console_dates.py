"""Times from the learning system arrive as text; show them the way people read them."""
from django import template
from django.utils import timezone
from django.utils.dateparse import parse_datetime

register = template.Library()


def _parse(value):
    try:
        d = parse_datetime(value) if isinstance(value, str) else value
    except ValueError:
        return None
    return timezone.make_aware(d) if d and timezone.is_naive(d) else d


@register.filter
def when(value):
    """2099-03-01T10:00:00+00:00 -> Sun 1 Mar 2099, 10:00"""
    d = _parse(value)
    return f"{timezone.localtime(d):%a} {timezone.localtime(d).day} {timezone.localtime(d):%b %Y, %H:%M}" if d else (value or "—")


@register.filter
def for_input(value):
    """The form a date-and-time field needs."""
    d = _parse(value)
    return f"{timezone.localtime(d):%Y-%m-%dT%H:%M}" if d else ""
